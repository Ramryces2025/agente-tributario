from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.common import APIModel


class FeedbackRequest(BaseModel):
    episode_id: UUID
    rating: int = Field(ge=1, le=5)
    comments: str | None = None
    is_answer_useful: bool
    detected_hallucination: bool


class FeedbackResponse(APIModel):
    feedback_id: UUID
    episode_id: UUID
    reward: float
    policy_updated: bool


class PolicyItem(APIModel):
    policy_name: str
    average_reward: float
    times_used: int
    parameters: dict
    updated_at: datetime | None = None


class PolicyListResponse(APIModel):
    items: list[PolicyItem]


class PolicyResetRequest(BaseModel):
    confirm: bool
