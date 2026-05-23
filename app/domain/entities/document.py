from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(slots=True)
class DocumentEntity:
    id: UUID
    title: str
    source_url: str | None
    document_type: str
    metadata: dict
    chunks_count: int
    created_at: datetime
