from uuid import UUID

from fastapi import APIRouter, Depends, Query

from app.api.dependencies import get_episode_query_service
from app.application.use_cases.get_episode_trace import EpisodeQueryService
from app.schemas.research import EpisodeListResponse, EpisodeTraceResponse

router = APIRouter()


@router.get("", response_model=EpisodeListResponse)
def list_episodes(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    service: EpisodeQueryService = Depends(get_episode_query_service),
) -> EpisodeListResponse:
    return service.list_episodes(limit=limit, offset=offset)


@router.get("/{episode_id}", response_model=EpisodeTraceResponse)
def get_episode(
    episode_id: UUID,
    service: EpisodeQueryService = Depends(get_episode_query_service),
) -> EpisodeTraceResponse:
    return service.get_trace(episode_id)
