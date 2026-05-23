from fastapi import APIRouter, Depends

from app.api.dependencies import get_agent_service, get_rag_service
from app.application.use_cases.run_research_episode import AutonomousAgentService, LangChainRagService
from app.schemas.research import RagQueryRequest, RagQueryResponse, ResearchRunRequest, ResearchRunResponse

router = APIRouter()


@router.post("/query", response_model=RagQueryResponse)
def direct_query(
    payload: RagQueryRequest,
    service: LangChainRagService = Depends(get_rag_service),
) -> RagQueryResponse:
    result = service.answer_question(payload)
    return RagQueryResponse(answer=result["answer"], sources=result["sources"])


@router.post("/run", response_model=ResearchRunResponse)
def run_research(
    payload: ResearchRunRequest,
    service: AutonomousAgentService = Depends(get_agent_service),
) -> ResearchRunResponse:
    return service.run(payload)
