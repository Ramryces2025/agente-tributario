from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field, HttpUrl

from app.schemas.common import APIModel


class DocumentIngestRequest(BaseModel):
    url: HttpUrl
    title: str = Field(min_length=3, max_length=255)
    document_type: str = Field(default="pdf")
    metadata: dict[str, Any] = Field(default_factory=dict)


class DocumentIngestResponse(APIModel):
    document_id: UUID
    status: str
    chunks_created: int


class DocumentSummary(APIModel):
    document_id: UUID = Field(validation_alias="id")
    title: str
    source_url: str | None
    chunks_count: int
    created_at: datetime


class DocumentDetailResponse(APIModel):
    document_id: UUID = Field(validation_alias="id")
    title: str
    source_url: str | None
    metadata: dict[str, Any] = Field(validation_alias="extra_metadata")
    chunks_count: int
    created_at: datetime


class DocumentListResponse(APIModel):
    items: list[DocumentSummary]
