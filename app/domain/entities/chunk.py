from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(slots=True)
class ChunkEntity:
    id: UUID
    document_id: UUID
    page_number: int | None
    chunk_index: int
    text: str
    vector_id: str
    created_at: datetime
