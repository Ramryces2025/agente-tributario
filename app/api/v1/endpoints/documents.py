import json
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, UploadFile

from app.api.dependencies import get_document_service
from app.application.use_cases.ingest_document import DocumentIngestionService
from app.core.exceptions import DomainError
from app.schemas.documents import (
    DocumentDetailResponse,
    DocumentIngestRequest,
    DocumentIngestResponse,
    DocumentListResponse,
)

router = APIRouter()


@router.post("/ingest-url", response_model=DocumentIngestResponse, status_code=201)
def ingest_url(
    payload: DocumentIngestRequest,
    service: DocumentIngestionService = Depends(get_document_service),
) -> DocumentIngestResponse:
    return service.ingest_from_url(payload)


@router.post("/upload", response_model=DocumentIngestResponse, status_code=201)
def upload_document(
    file: UploadFile = File(...),
    title: str = Form(...),
    metadata: str | None = Form(default=None),
    service: DocumentIngestionService = Depends(get_document_service),
) -> DocumentIngestResponse:
    if metadata is None or not metadata.strip():
        parsed_metadata = {}
    else:
        try:
            parsed_metadata = json.loads(metadata)
        except json.JSONDecodeError as exc:
            raise DomainError("El campo metadata debe ser un JSON válido.", status_code=400) from exc
        if not isinstance(parsed_metadata, dict):
            raise DomainError("El campo metadata debe ser un objeto JSON.", status_code=400)
    return service.ingest_upload(file.file, file.filename, title, parsed_metadata)


@router.get("", response_model=DocumentListResponse)
def list_documents(service: DocumentIngestionService = Depends(get_document_service)) -> DocumentListResponse:
    return service.list_documents()


@router.get("/{document_id}", response_model=DocumentDetailResponse)
def get_document(
    document_id: UUID,
    service: DocumentIngestionService = Depends(get_document_service),
) -> DocumentDetailResponse:
    return service.get_document(document_id)


@router.delete("/{document_id}")
def delete_document(
    document_id: UUID,
    service: DocumentIngestionService = Depends(get_document_service),
) -> dict[str, str]:
    return service.delete_document(document_id)
