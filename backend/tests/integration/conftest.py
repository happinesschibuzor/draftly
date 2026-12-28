"""Fixtures for API integration tests."""

import pytest


@pytest.fixture
def user_accounts(client):
    """Register an owner, editor, and viewer for integration tests."""

    accounts = {
        "owner": {
            "email": "owner@test.com",
            "full_name": "Test Owner",
            "password": "OwnerPass123!",
        },
        "editor": {
            "email": "editor@test.com",
            "full_name": "Test Editor",
            "password": "EditorPass123!",
        },
        "viewer": {
            "email": "viewer@test.com",
            "full_name": "Test Viewer",
            "password": "ViewerPass123!",
        },
    }

    for account in accounts.values():
        response = client.post(
            "/api/v1/auth/register",
            json=account,
        )
        assert response.status_code == 201, response.text
        account["token"] = response.json()["access_token"]
        account["user"] = response.json()["user"]
        account["headers"] = {"Authorization": f"Bearer {account['token']}"}

    return accounts
