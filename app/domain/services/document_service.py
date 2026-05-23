from abc import ABC, abstractmethod
from typing import BinaryIO
from uuid import UUID

from app.schemas.documents import (
    DocumentDetailResponse,
    DocumentIngestRequest,
    DocumentIngestResponse,
    DocumentListResponse,
)


class DocumentService(ABC):
    @abstractmethod
    def ingest_from_url(self, payload: DocumentIngestRequest) -> DocumentIngestResponse:
        raise NotImplementedError

    @abstractmethod
    def ingest_upload(
        self,
        file_stream: BinaryIO,
        filename: str,
        title: str,
        metadata: dict | None,
    ) -> DocumentIngestResponse:
        raise NotImplementedError

    @abstractmethod
    def list_documents(self) -> DocumentListResponse:
        raise NotImplementedError

    @abstractmethod
    def get_document(self, document_id: UUID) -> DocumentDetailResponse:
        raise NotImplementedError

    @abstractmethod
    def delete_document(self, document_id: UUID) -> dict[str, str]:
        raise NotImplementedError
