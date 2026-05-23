from collections.abc import Generator
from datetime import datetime, timezone
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import (
    get_agent_service,
    get_document_service,
    get_episode_query_service,
    get_feedback_service,
    get_policy_service,
    get_rag_service,
)
from app.main import create_app
from app.schemas.documents import DocumentDetailResponse, DocumentIngestResponse, DocumentListResponse, DocumentSummary
from app.schemas.feedback import FeedbackResponse, PolicyItem, PolicyListResponse
from app.schemas.research import (
    EpisodeItem,
    EpisodeListResponse,
    EpisodeTraceResponse,
    EpisodeStep,
    RagQueryResponse,
    ResearchRunResponse,
    ResearchSource,
)


class FakeState:
    def __init__(self) -> None:
        self.document_id = uuid4()
        self.episode_id = uuid4()


class FakeDocumentService:
    def __init__(self, state: FakeState) -> None:
        self.state = state

    def ingest_from_url(self, payload):
        return DocumentIngestResponse(document_id=self.state.document_id, status="indexed", chunks_created=3)

    def ingest_upload(self, file_stream, filename, title, metadata):
        return DocumentIngestResponse(document_id=self.state.document_id, status="indexed", chunks_created=2)

    def list_documents(self):
        return DocumentListResponse(
            items=[
                DocumentSummary(
                    document_id=self.state.document_id,
                    title="Manual Renta 2024 Tomo 1",
                    source_url="https://example.com/test.pdf",
                    chunks_count=3,
                    created_at=datetime.now(timezone.utc),
                )
            ]
        )

    def get_document(self, document_id: UUID):
        return DocumentDetailResponse(
            document_id=document_id,
            title="Manual Renta 2024 Tomo 1",
            source_url="https://example.com/test.pdf",
            metadata={"source": "AEAT"},
            chunks_count=3,
            created_at=datetime.now(timezone.utc),
        )

    def delete_document(self, document_id: UUID):
        return {"document_id": str(document_id), "status": "deleted"}


class FakeRagService:
    def answer_question(self, payload):
        return {
            "answer": "Respuesta basada en corpus.",
            "sources": [
                ResearchSource(
                    document_title="Manual Renta 2024 Tomo 1",
                    page_number=315,
                    chunk_id=uuid4(),
                    score=0.79,
                )
            ],
        }


class FakeAgentService:
    def __init__(self, state: FakeState) -> None:
        self.state = state

    def run(self, payload):
        return ResearchRunResponse(
            episode_id=self.state.episode_id,
            goal=payload.goal,
            status="completed",
            plan=["Identificar perfil fiscal", "Analizar gastos deducibles"],
            final_answer="Respuesta final estructurada.\n\nAdvertencia: Esta respuesta es informativa.",
            sources=[
                ResearchSource(
                    document_title="Manual Renta 2024 Tomo 1",
                    page_number=230,
                    chunk_id=uuid4(),
                    score=0.82,
                )
            ],
            steps_executed=4,
            policy_used="balanced",
        )


class FakeEpisodeQueryService:
    def __init__(self, state: FakeState) -> None:
        self.state = state

    def list_episodes(self, limit: int, offset: int):
        return EpisodeListResponse(
            items=[
                EpisodeItem(
                    episode_id=self.state.episode_id,
                    goal="Objetivo de prueba",
                    status="completed",
                    policy_used="balanced",
                    created_at=datetime.now(timezone.utc),
                )
            ],
            total=1,
        )

    def get_trace(self, episode_id: UUID):
        return EpisodeTraceResponse(
            episode_id=episode_id,
            goal="Objetivo de prueba",
            status="completed",
            plan=["Paso 1"],
            steps=[
                EpisodeStep(
                    step_number=1,
                    action="PLAN",
                    input="Objetivo de prueba",
                    output="Paso 1",
                    reasoning_summary="Resumen",
                    sources=[],
                )
            ],
            final_answer="Respuesta final estructurada.",
            created_at=datetime.now(timezone.utc),
        )


class FakeFeedbackService:
    def submit(self, payload):
        return FeedbackResponse(
            feedback_id=uuid4(),
            episode_id=payload.episode_id,
            reward=5.8,
            policy_updated=True,
        )


class FakePolicyService:
    def list_policies(self):
        return PolicyListResponse(
            items=[
                PolicyItem(
                    policy_name="balanced",
                    average_reward=4.7,
                    times_used=20,
                    parameters={"rag_top_k": 6, "planning_depth": 4, "refinement_enabled": True},
                )
            ]
        )

    def reset(self):
        return {"status": "reset_completed"}


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    state = FakeState()
    app = create_app()
    app.dependency_overrides[get_document_service] = lambda: FakeDocumentService(state)
    app.dependency_overrides[get_rag_service] = lambda: FakeRagService()
    app.dependency_overrides[get_agent_service] = lambda: FakeAgentService(state)
    app.dependency_overrides[get_episode_query_service] = lambda: FakeEpisodeQueryService(state)
    app.dependency_overrides[get_feedback_service] = lambda: FakeFeedbackService()
    app.dependency_overrides[get_policy_service] = lambda: FakePolicyService()
    with TestClient(app) as test_client:
        yield test_client
