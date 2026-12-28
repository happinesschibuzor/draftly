"""Integration tests for document CRUD, sharing, and imports."""

from io import BytesIO


def create_document(client, headers, title="Integration Test Document"):
    """Create a document and return its response data."""

    response = client.post(
        "/api/v1/documents",
        headers=headers,
        json={
            "title": title,
            "content": {
                "type": "doc",
                "content": [
                    {
                        "type": "paragraph",
                        "content": [{"type": "text", "text": "Initial content"}],
                    }
                ],
            },
        },
    )

    assert response.status_code == 201, response.text
    return response.json()


def test_create_document(client, user_accounts):
    document = create_document(
        client,
        user_accounts["owner"]["headers"],
    )

    assert document["id"]
    assert document["title"] == "Integration Test Document"
    assert document["owner_id"] == user_accounts["owner"]["user"]["id"]


def test_get_document(client, user_accounts):
    document = create_document(client, user_accounts["owner"]["headers"])

    response = client.get(
        f"/api/v1/documents/{document['id']}",
        headers=user_accounts["owner"]["headers"],
    )

    assert response.status_code == 200
    assert response.json()["id"] == document["id"]


def test_list_documents(client, user_accounts):
    headers = user_accounts["owner"]["headers"]

    create_document(client, headers, "First Document")
    create_document(client, headers, "Second Document")

    response = client.get("/api/v1/documents", headers=headers)

    assert response.status_code == 200
    titles = [item["title"] for item in response.json()]
    assert "First Document" in titles
    assert "Second Document" in titles


def test_update_document(client, user_accounts):
    headers = user_accounts["owner"]["headers"]
    document = create_document(client, headers)

    response = client.patch(
        f"/api/v1/documents/{document['id']}",
        headers=headers,
        json={"title": "Updated Document"},
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated Document"


def test_user_cannot_access_unshared_document(client, user_accounts):
    document = create_document(client, user_accounts["owner"]["headers"])

    response = client.get(
        f"/api/v1/documents/{document['id']}",
        headers=user_accounts["viewer"]["headers"],
    )

    assert response.status_code == 404


def test_share_document_with_editor(client, user_accounts):
    document = create_document(client, user_accounts["owner"]["headers"])

    response = client.post(
        f"/api/v1/documents/{document['id']}/shares",
        headers=user_accounts["owner"]["headers"],
        json={
            "email": "editor@test.com",
            "role": "editor",
        },
    )

    assert response.status_code == 201
    assert response.json()["email"] == "editor@test.com"
    assert response.json()["role"] == "editor"


def test_editor_can_view_and_update_shared_document(client, user_accounts):
    document = create_document(client, user_accounts["owner"]["headers"])

    client.post(
        f"/api/v1/documents/{document['id']}/shares",
        headers=user_accounts["owner"]["headers"],
        json={"email": "editor@test.com", "role": "editor"},
    )

    editor_headers = user_accounts["editor"]["headers"]

    get_response = client.get(
        f"/api/v1/documents/{document['id']}",
        headers=editor_headers,
    )
    assert get_response.status_code == 200

    update_response = client.patch(
        f"/api/v1/documents/{document['id']}",
        headers=editor_headers,
        json={"title": "Edited by Collaborator"},
    )

    assert update_response.status_code == 200
    assert update_response.json()["title"] == "Edited by Collaborator"


def test_share_document_with_viewer(client, user_accounts):
    document = create_document(client, user_accounts["owner"]["headers"])

    share_response = client.post(
        f"/api/v1/documents/{document['id']}/shares",
        headers=user_accounts["owner"]["headers"],
        json={"email": "viewer@test.com", "role": "viewer"},
    )

    assert share_response.status_code == 201
    assert share_response.json()["role"] == "viewer"

    view_response = client.get(
        f"/api/v1/documents/{document['id']}",
        headers=user_accounts["viewer"]["headers"],
    )

    assert view_response.status_code == 200


def test_viewer_cannot_edit_document(client, user_accounts):
    document = create_document(client, user_accounts["owner"]["headers"])

    client.post(
        f"/api/v1/documents/{document['id']}/shares",
        headers=user_accounts["owner"]["headers"],
        json={"email": "viewer@test.com", "role": "viewer"},
    )

    response = client.patch(
        f"/api/v1/documents/{document['id']}",
        headers=user_accounts["viewer"]["headers"],
        json={"title": "Unauthorized Change"},
    )

    assert response.status_code == 403


def test_editor_cannot_manage_sharing(client, user_accounts):
    document = create_document(client, user_accounts["owner"]["headers"])

    client.post(
        f"/api/v1/documents/{document['id']}/shares",
        headers=user_accounts["owner"]["headers"],
        json={"email": "editor@test.com", "role": "editor"},
    )

    response = client.post(
        f"/api/v1/documents/{document['id']}/shares",
        headers=user_accounts["editor"]["headers"],
        json={"email": "viewer@test.com", "role": "viewer"},
    )

    assert response.status_code == 403


def test_only_owner_can_list_shares(client, user_accounts):
    document = create_document(client, user_accounts["owner"]["headers"])

    client.post(
        f"/api/v1/documents/{document['id']}/shares",
        headers=user_accounts["owner"]["headers"],
        json={"email": "editor@test.com", "role": "editor"},
    )

    owner_response = client.get(
        f"/api/v1/documents/{document['id']}/shares",
        headers=user_accounts["owner"]["headers"],
    )
    assert owner_response.status_code == 200
    assert len(owner_response.json()) == 1

    editor_response = client.get(
        f"/api/v1/documents/{document['id']}/shares",
        headers=user_accounts["editor"]["headers"],
    )
    assert editor_response.status_code == 403


def test_owner_can_update_existing_share_role(client, user_accounts):
    document = create_document(client, user_accounts["owner"]["headers"])
    url = f"/api/v1/documents/{document['id']}/shares"
    headers = user_accounts["owner"]["headers"]

    first_response = client.post(
        url,
        headers=headers,
        json={"email": "viewer@test.com", "role": "viewer"},
    )
    assert first_response.status_code == 201

    second_response = client.post(
        url,
        headers=headers,
        json={"email": "viewer@test.com", "role": "editor"},
    )

    assert second_response.status_code == 201
    assert second_response.json()["role"] == "editor"


def test_owner_can_remove_share(client, user_accounts):
    document = create_document(client, user_accounts["owner"]["headers"])

    share_response = client.post(
        f"/api/v1/documents/{document['id']}/shares",
        headers=user_accounts["owner"]["headers"],
        json={"email": "viewer@test.com", "role": "viewer"},
    )
    share_id = share_response.json()["id"]

    delete_response = client.delete(
        f"/api/v1/documents/{document['id']}/shares/{share_id}",
        headers=user_accounts["owner"]["headers"],
    )

    assert delete_response.status_code == 204

    access_response = client.get(
        f"/api/v1/documents/{document['id']}",
        headers=user_accounts["viewer"]["headers"],
    )
    assert access_response.status_code == 404


def test_non_owner_cannot_delete_document(client, user_accounts):
    document = create_document(client, user_accounts["owner"]["headers"])

    client.post(
        f"/api/v1/documents/{document['id']}/shares",
        headers=user_accounts["owner"]["headers"],
        json={"email": "editor@test.com", "role": "editor"},
    )

    response = client.delete(
        f"/api/v1/documents/{document['id']}",
        headers=user_accounts["editor"]["headers"],
    )

    assert response.status_code == 403


def test_owner_can_delete_document(client, user_accounts):
    headers = user_accounts["owner"]["headers"]
    document = create_document(client, headers)

    response = client.delete(
        f"/api/v1/documents/{document['id']}",
        headers=headers,
    )

    assert response.status_code == 204

    get_response = client.get(
        f"/api/v1/documents/{document['id']}",
        headers=headers,
    )
    assert get_response.status_code == 404


def test_import_txt_file(client, user_accounts):
    response = client.post(
        "/api/v1/documents/import",
        headers=user_accounts["owner"]["headers"],
        files={
            "file": (
                "meeting-notes.txt",
                BytesIO(b"Meeting notes\nAction items"),
                "text/plain",
            )
        },
    )

    assert response.status_code == 201, response.text

    document = response.json()
    assert document["title"] == "meeting-notes"
    assert document["content"]["type"] == "doc"
    assert len(document["content"]["content"]) == 2


def test_import_markdown_file(client, user_accounts):
    response = client.post(
        "/api/v1/documents/import",
        headers=user_accounts["owner"]["headers"],
        files={
            "file": (
                "project.md",
                BytesIO(b"# Project\n\nProject overview"),
                "text/markdown",
            )
        },
    )

    assert response.status_code == 201
    assert response.json()["title"] == "project"


def test_import_rejects_unsupported_file_type(client, user_accounts):
    response = client.post(
        "/api/v1/documents/import",
        headers=user_accounts["owner"]["headers"],
        files={
            "file": (
                "image.png",
                BytesIO(b"not an image"),
                "image/png",
            )
        },
    )

    assert response.status_code == 400


def test_import_rejects_invalid_utf8(client, user_accounts):
    response = client.post(
        "/api/v1/documents/import",
        headers=user_accounts["owner"]["headers"],
        files={
            "file": (
                "invalid.txt",
                BytesIO(b"\xff\xfe\xfa"),
                "text/plain",
            )
        },
    )

    assert response.status_code == 400


def test_import_requires_authentication(client):
    response = client.post(
        "/api/v1/documents/import",
        files={
            "file": (
                "notes.txt",
                BytesIO(b"Some notes"),
                "text/plain",
            )
        },
    )

    assert response.status_code == 401
