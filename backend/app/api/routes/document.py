
"""Document CRUD, sharing and import endpoints."""

from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import settings
from app.core.database import get_db
from app.models.document import Document, DocumentShare
from app.models.user import User
from app.schemas.document import (
    DocumentCreate,
    DocumentResponse,
    DocumentUpdate,
    ShareCreate,
    ShareResponse,
)

router = APIRouter(prefix="/documents", tags=["Documents"])
ALLOWED_EXTENSIONS = {".txt", ".md"}


def get_access(db: Session, document_id: str, user: User):
    """Return a document and the user's effective role."""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    if document.owner_id == user.id:
        return document, "owner"

    share = (
        db.query(DocumentShare)
        .filter(
            DocumentShare.document_id == document_id,
            DocumentShare.user_id == user.id,
        )
        .first()
    )
    if not share:
        raise HTTPException(status_code=404, detail="Document not found")

    return document, share.role


def document_response(document: Document, role: str) -> dict:
    """Serialize a document with the requesting user's effective role."""
    return {
        "id": document.id,
        "title": document.title,
        "content": document.content,
        "owner_id": document.owner_id,
        "created_at": document.created_at,
        "updated_at": document.updated_at,
        "access_role": role,
    }


def require_editor(db: Session, document_id: str, user: User):
    document, role = get_access(db, document_id, user)
    if role not in {"owner", "editor"}:
        raise HTTPException(status_code=403, detail="Editor access is required")
    return document, role


@router.get("", response_model=list[DocumentResponse])
def list_documents(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """List documents owned by or shared with the current user."""

    shared_with_user = (
        db.query(DocumentShare.id)
        .filter(
            DocumentShare.document_id == Document.id,
            DocumentShare.user_id == user.id,
        )
        .exists()
    )

    documents = (
        db.query(Document)
        .filter(
            or_(
                Document.owner_id == user.id,
                shared_with_user,
            )
        )
        .order_by(Document.updated_at.desc())
        .all()
    )

    responses = []
    for document in documents:
        _, role = get_access(db, document.id, user)
        responses.append(document_response(document, role))

    return responses


@router.post("", response_model=DocumentResponse, status_code=201)
def create_document(
    payload: DocumentCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    document = Document(
        id=str(uuid4()),
        title=payload.title.strip(),
        content=payload.content,
        owner_id=user.id,
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    return document_response(document, "owner")


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(
    document_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    document, role = get_access(db, document_id, user)
    return document_response(document, role)


@router.patch("/{document_id}", response_model=DocumentResponse)
def update_document(
    document_id: str,
    payload: DocumentUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    document, role = require_editor(db, document_id, user)

    if payload.title is not None:
        document.title = payload.title.strip()
    if payload.content is not None:
        document.content = payload.content

    db.commit()
    db.refresh(document)
    return document_response(document, role)


@router.delete("/{document_id}", status_code=204)
def delete_document(
    document_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    document, role = get_access(db, document_id, user)
    if role != "owner":
        raise HTTPException(status_code=403, detail="Only the owner can delete")

    db.delete(document)
    db.commit()


@router.post("/{document_id}/shares", response_model=ShareResponse, status_code=201)
def share_document(
    document_id: str,
    payload: ShareCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    document, role = get_access(db, document_id, user)
    if role != "owner":
        raise HTTPException(
            status_code=403,
            detail="Only the owner can manage sharing",
        )

    target = db.query(User).filter(User.email == payload.email.lower().strip()).first()
    if not target:
        raise HTTPException(status_code=404, detail="User account not found")
    if target.id == user.id:
        raise HTTPException(status_code=400, detail="You already own this document")

    share = (
        db.query(DocumentShare)
        .filter(
            DocumentShare.document_id == document.id,
            DocumentShare.user_id == target.id,
        )
        .first()
    )

    if share:
        share.role = payload.role
    else:
        share = DocumentShare(
            id=str(uuid4()),
            document_id=document.id,
            user_id=target.id,
            role=payload.role,
        )
        db.add(share)

    db.commit()
    db.refresh(share)

    return ShareResponse(
        id=share.id,
        document_id=document.id,
        user_id=target.id,
        email=target.email,
        full_name=target.full_name,
        role=share.role,
    )


@router.get("/{document_id}/shares", response_model=list[ShareResponse])
def list_shares(
    document_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    document, role = get_access(db, document_id, user)
    if role != "owner":
        raise HTTPException(
            status_code=403,
            detail="Only the owner can view sharing",
        )

    shares = (
        db.query(DocumentShare, User)
        .join(User, User.id == DocumentShare.user_id)
        .filter(DocumentShare.document_id == document.id)
        .all()
    )

    return [
        ShareResponse(
            id=share.id,
            document_id=document.id,
            user_id=target.id,
            email=target.email,
            full_name=target.full_name,
            role=share.role,
        )
        for share, target in shares
    ]


@router.delete("/{document_id}/shares/{share_id}", status_code=204)
def remove_share(
    document_id: str,
    share_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    document, role = get_access(db, document_id, user)
    if role != "owner":
        raise HTTPException(
            status_code=403,
            detail="Only the owner can manage sharing",
        )

    share = (
        db.query(DocumentShare)
        .filter(
            DocumentShare.id == share_id,
            DocumentShare.document_id == document.id,
        )
        .first()
    )
    if not share:
        raise HTTPException(status_code=404, detail="Share not found")

    db.delete(share)
    db.commit()


@router.post("/import", response_model=DocumentResponse, status_code=201)
async def import_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Import a plain-text or Markdown file as a new document."""
    filename = Path(file.filename or "").name
    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only TXT and Markdown files are supported",
        )

    content_bytes = await file.read(settings.max_upload_size_mb * 1024 * 1024 + 1)
    if len(content_bytes) > settings.max_upload_size_mb * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="File exceeds the upload size limit",
        )

    try:
        text = content_bytes.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise HTTPException(
            status_code=400,
            detail="File must be UTF-8 encoded",
        ) from exc

    paragraphs = [
        {
            "type": "paragraph",
            "content": [{"type": "text", "text": line}],
        }
        if line.strip()
        else {"type": "paragraph"}
        for line in text.splitlines()
    ]

    document = Document(
        id=str(uuid4()),
        title=Path(filename).stem[:200] or "Imported document",
        owner_id=user.id,
        content={
            "type": "doc",
            "content": paragraphs or [{"type": "paragraph"}],
        },
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    return document_response(document, "owner")
