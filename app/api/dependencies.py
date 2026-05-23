from fastapi import Depends
from sqlalchemy.orm import Session

from app.application.use_cases.get_episode_trace import EpisodeQueryService
from app.application.use_cases.ingest_document import DocumentIngestionService
from app.application.use_cases.run_research_episode import AutonomousAgentService, LangChainRagService
from app.application.use_cases.submit_feedback import EpisodeFeedbackService, PolicyService
from app.core.config import Settings, get_settings
from app.infrastructure.db.session import get_db


def get_app_settings() -> Settings:
    return get_settings()


def get_document_service(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_app_settings),
) -> DocumentIngestionService:
    return DocumentIngestionService(db, settings)


def get_rag_service(settings: Settings = Depends(get_app_settings)) -> LangChainRagService:
    return LangChainRagService(settings)


def get_agent_service(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_app_settings),
) -> AutonomousAgentService:
    return AutonomousAgentService(db, settings)


def get_episode_query_service(db: Session = Depends(get_db)) -> EpisodeQueryService:
    return EpisodeQueryService(db)


def get_feedback_service(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_app_settings),
) -> EpisodeFeedbackService:
    return EpisodeFeedbackService(db, settings)


def get_policy_service(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_app_settings),
) -> PolicyService:
    return PolicyService(db, settings)
