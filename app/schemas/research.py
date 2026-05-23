from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.common import APIModel


class ResearchSource(APIModel):
    document_title: str
    page_number: int | None = None
    chunk_id: UUID | None = None
    score: float | None = None


class RagQueryRequest(BaseModel):
    question: str = Field(min_length=5)
    top_k: int | None = Field(default=None, ge=1, le=20)
    include_sources: bool = True


class RagQueryResponse(APIModel):
    answer: str
    sources: list[ResearchSource]


class ResearchRunRequest(BaseModel):
    goal: str = Field(min_length=10)
    tax_year: str = Field(default="2024")
    autonomous_mode: bool = True
    max_steps: int = Field(default=8, ge=1, le=20)
    policy_name: str | None = None
    include_sources: bool = True


class ResearchRunResponse(APIModel):
    episode_id: UUID
    goal: str
    status: str
    plan: list[str]
    final_answer: str
    sources: list[ResearchSource]
    steps_executed: int
    policy_used: str


class EpisodeItem(APIModel):
    episode_id: UUID = Field(validation_alias="id")
    goal: str
    status: str
    policy_used: str
    created_at: datetime


class EpisodeListResponse(APIModel):
    items: list[EpisodeItem]
    total: int


class EpisodeStep(APIModel):
    step_number: int
    action: str
    input: str = Field(validation_alias="input_text")
    output: str = Field(validation_alias="output_text")
    reasoning_summary: str
    sources: list[dict]


class EpisodeTraceResponse(APIModel):
    episode_id: UUID = Field(validation_alias="id")
    goal: str
    status: str
    plan: list[str]
    steps: list[EpisodeStep]
    final_answer: str | None
    created_at: datetime
