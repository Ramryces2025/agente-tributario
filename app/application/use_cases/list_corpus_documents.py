from sqlalchemy.orm import Session

from app.core.config import Settings
from app.application.use_cases.ingest_document import DocumentIngestionService


def build_document_service(db: Session, settings: Settings) -> DocumentIngestionService:
    return DocumentIngestionService(db=db, settings=settings)
