"""Document request and response schemas."""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class DocumentCreate(BaseModel):
    title: str = Field(default="Untitled document", min_length=1, max_length=200)
    content: dict[str, Any] = Field(
        default_factory=lambda: {
            "type": "doc",
            "content": [{"type": "paragraph"}],
        }
    )


class DocumentUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    content: dict[str, Any] | None = None


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    content: dict[str, Any]
    owner_id: str
    created_at: datetime
    updated_at: datetime
    access_role: Literal["owner", "editor", "viewer"] = "owner"


class ShareCreate(BaseModel):
    email: str
    role: Literal["editor", "viewer"] = "viewer"


class ShareResponse(BaseModel):
    id: str
    document_id: str
    user_id: str
    email: str
    full_name: str
    role: str
