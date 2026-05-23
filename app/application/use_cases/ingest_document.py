from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.exceptions import DomainError
from app.core.security import validate_remote_pdf_url
from app.domain.services.document_service import DocumentService
from app.infrastructure.db.models import DocumentChunkModel
from app.infrastructure.db.repositories import DocumentRepository
from app.infrastructure.llm.ollama_client import EmbeddingsFactory
from app.infrastructure.loaders.pdf_loader import PDFLoader
from app.infrastructure.loaders.web_pdf_downloader import WebPDFDownloader
from app.infrastructure.vectorstore.qdrant_client import VectorStoreFactory
from app.infrastructure.vectorstore.retriever import QdrantRetriever
from app.schemas.documents import (
    DocumentDetailResponse,
    DocumentIngestRequest,
    DocumentIngestResponse,
    DocumentListResponse,
)


class DocumentIngestionService(DocumentService):
    def __init__(self, db: Session, settings: Settings) -> None:
        self.db = db
        self.settings = settings
        self.repository = DocumentRepository(db)
        self.downloader = WebPDFDownloader(settings.upload_max_mb)
        self.loader = PDFLoader()
        self.embeddings = EmbeddingsFactory.create(settings)
        self.vector_client = VectorStoreFactory.create(settings)
        self.retriever = QdrantRetriever(settings)

    def ingest_from_url(self, payload: DocumentIngestRequest) -> DocumentIngestResponse:
        validate_remote_pdf_url(str(payload.url))
        existing = self.repository.get_by_source_url(str(payload.url))
        if existing:
            raise DomainError("El documento ya fue indexado.", status_code=409)
        content = self.downloader.download(str(payload.url))
        return self._ingest_pdf_bytes(
            content=content,
            title=payload.title,
            source_url=str(payload.url),
            document_type=payload.document_type,
            metadata=payload.metadata,
        )

    def ingest_upload(self, file_stream, filename: str, title: str, metadata: dict | None) -> DocumentIngestResponse:
        if not filename.lower().endswith(".pdf"):
            raise DomainError("El archivo debe ser un PDF.", status_code=400)
        content = file_stream.read()
        if len(content) > self.settings.upload_max_mb * 1024 * 1024:
            raise DomainError("El PDF supera el tamaño máximo permitido.", status_code=400)
        return self._ingest_pdf_bytes(
            content=content,
            title=title,
            source_url=None,
            document_type="pdf",
            metadata=metadata or {},
        )

    def _ingest_pdf_bytes(
        self,
        *,
        content: bytes,
        title: str,
        source_url: str | None,
        document_type: str,
        metadata: dict,
    ) -> DocumentIngestResponse:
        pages = self.loader.extract_pages(content)
        if not pages:
            raise DomainError("No se pudo extraer texto del PDF.", status_code=400)
        chunks = self.loader.chunk_pages(
            pages,
            chunk_size=self.settings.rag_chunk_size,
            chunk_overlap=self.settings.rag_chunk_overlap,
        )
        document = self.repository.create(
            title=title,
            source_url=source_url,
            document_type=document_type,
            metadata=metadata,
        )

        vectors = []
        db_chunks = []
        from qdrant_client import models

        for chunk in chunks:
            vector = self.embeddings.embed_query(chunk["text"])
            chunk_model = DocumentChunkModel(
                document_id=document.id,
                page_number=chunk["page_number"],
                chunk_index=chunk["chunk_index"],
                text=chunk["text"],
                vector_id=f"{document.id}-{chunk['chunk_index']}",
            )
            db_chunks.append(chunk_model)
            vectors.append(
                models.PointStruct(
                    id=str(chunk_model.id or f"{document.id}-{chunk['chunk_index']}"),
                    vector=vector,
                    payload={
                        "chunk_id": str(chunk_model.id),
                        "document_id": str(document.id),
                        "document_title": title,
                        "page_number": chunk["page_number"],
                        "text": chunk["text"],
                    },
                )
            )

        self.repository.add_chunks(db_chunks)
        for point, db_chunk in zip(vectors, db_chunks, strict=True):
            point.id = str(db_chunk.id)
            point.payload["chunk_id"] = str(db_chunk.id)
        self._upsert_vectors_in_batches(vectors)
        self.repository.update_chunks_count(document, len(db_chunks))
        self.db.commit()
        return DocumentIngestResponse(document_id=document.id, status="indexed", chunks_created=len(db_chunks))

    def _upsert_vectors_in_batches(self, vectors: list) -> None:
        batch_size = self.settings.qdrant_upsert_batch_size
        try:
            for start in range(0, len(vectors), batch_size):
                batch = vectors[start : start + batch_size]
                self.vector_client.upsert(
                    collection_name=self.settings.qdrant_collection,
                    points=batch,
                    wait=True,
                )
        except Exception as exc:
            raise DomainError(
                "Error al indexar vectores en Qdrant. Reduce el tamaño del lote o revisa la configuración del vector store.",
                status_code=500,
            ) from exc

    def list_documents(self) -> DocumentListResponse:
        return DocumentListResponse(items=self.repository.list_all())

    def get_document(self, document_id):
        return DocumentDetailResponse.model_validate(self.repository.get(document_id))

    def delete_document(self, document_id):
        document = self.repository.get(document_id)
        self.retriever.delete_document(document_id)
        self.repository.delete(document)
        self.db.commit()
        return {"document_id": str(document_id), "status": "deleted"}
