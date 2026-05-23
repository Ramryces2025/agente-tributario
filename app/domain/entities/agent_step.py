from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(slots=True)
class AgentStepEntity:
    id: UUID
    episode_id: UUID
    step_number: int
    action: str
    input_text: str
    output_text: str
    reasoning_summary: str
    sources: list[dict]
    created_at: datetime
