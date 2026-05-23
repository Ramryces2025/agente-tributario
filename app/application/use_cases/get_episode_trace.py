from sqlalchemy.orm import Session

from app.infrastructure.db.repositories import EpisodeRepository
from app.schemas.research import EpisodeListResponse, EpisodeTraceResponse


class EpisodeQueryService:
    def __init__(self, db: Session) -> None:
        self.repository = EpisodeRepository(db)

    def list_episodes(self, limit: int, offset: int) -> EpisodeListResponse:
        items, total = self.repository.list_paginated(limit=limit, offset=offset)
        return EpisodeListResponse(items=items, total=total)

    def get_trace(self, episode_id) -> EpisodeTraceResponse:
        episode = self.repository.get(episode_id)
        steps = self.repository.steps(episode_id)
        payload = {
            "id": episode.id,
            "goal": episode.goal,
            "status": episode.status,
            "plan": episode.plan,
            "steps": steps,
            "final_answer": episode.final_answer,
            "created_at": episode.created_at,
        }
        return EpisodeTraceResponse.model_validate(payload)
