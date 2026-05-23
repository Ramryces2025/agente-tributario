from dataclasses import dataclass
from uuid import UUID

from app.core.config import Settings
from app.infrastructure.vectorstore.qdrant_client import VectorStoreFactory


@dataclass(slots=True)
class RetrievedChunk:
    chunk_id: UUID
    document_id: UUID
    document_title: str
    page_number: int | None
    text: str
    score: float


class QdrantRetriever:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = VectorStoreFactory.create(settings)

    def search(self, query_vector: list[float], top_k: int) -> list[RetrievedChunk]:
        results = self.client.query_points(
            collection_name=self.settings.qdrant_collection,
            query=query_vector,
            limit=top_k,
            score_threshold=self.settings.rag_min_score,
            with_payload=True,
        ).points
        items: list[RetrievedChunk] = []
        for point in results:
            payload = point.payload or {}
            items.append(
                RetrievedChunk(
                    chunk_id=UUID(str(payload["chunk_id"])),
                    document_id=UUID(str(payload["document_id"])),
                    document_title=str(payload["document_title"]),
                    page_number=payload.get("page_number"),
                    text=str(payload["text"]),
                    score=float(point.score or 0.0),
                )
            )
        return items

    def delete_document(self, document_id: UUID) -> None:
        from qdrant_client import models

        self.client.delete(
            collection_name=self.settings.qdrant_collection,
            points_selector=models.FilterSelector(
                filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="document_id",
                            match=models.MatchValue(value=str(document_id)),
                        )
                    ]
                )
            ),
        )
