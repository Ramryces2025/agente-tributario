from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(slots=True)
class FeedbackEntity:
    id: UUID
    episode_id: UUID
    rating: int
    comments: str | None
    is_answer_useful: bool
    detected_hallucination: bool
    reward: float
    created_at: datetime
