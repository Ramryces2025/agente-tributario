from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(slots=True)
class EpisodeEntity:
    id: UUID
    goal: str
    status: str
    policy_used: str
    plan: list[str]
    final_answer: str | None
    created_at: datetime
    completed_at: datetime | None
