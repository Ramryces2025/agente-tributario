from pydantic import BaseModel


class Citation(BaseModel):
    document_title: str
    page_number: int | None = None
    chunk_id: str | None = None
    score: float | None = None
