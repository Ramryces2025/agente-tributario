from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.dependencies import get_app_settings
from app.core.config import Settings
from app.infrastructure.db.session import get_db
from app.infrastructure.llm.ollama_client import OllamaClient
from app.infrastructure.vectorstore.qdrant_client import VectorStoreFactory
from app.schemas.common import DependencyHealthResponse, HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health(settings: Settings = Depends(get_app_settings)) -> HealthResponse:
    return HealthResponse(status="ok", service=settings.app_name, version=settings.app_version)


@router.get("/health/dependencies", response_model=DependencyHealthResponse)
def health_dependencies(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_app_settings),
) -> DependencyHealthResponse:
    postgres_status = "ok"
    qdrant_status = "ok"

    try:
        db.execute(text("SELECT 1"))
    except Exception:
        postgres_status = "error"

    try:
        VectorStoreFactory.create(settings).get_collections()
    except Exception:
        qdrant_status = "error"

    ollama_status = OllamaClient(settings).healthcheck()
    return DependencyHealthResponse(
        postgres=postgres_status,
        qdrant=qdrant_status,
        ollama=ollama_status,
        model=settings.ollama_model,
        embedding_model=settings.ollama_embedding_model,
    )
