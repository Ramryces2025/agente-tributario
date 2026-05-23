from datetime import datetime

from pydantic import BaseModel, ConfigDict


class APIModel(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class HealthResponse(APIModel):
    status: str
    service: str
    version: str


class DependencyHealthResponse(APIModel):
    postgres: str
    qdrant: str
    ollama: str
    model: str
    embedding_model: str


class MessageResponse(APIModel):
    status: str
    detail: str | None = None
    timestamp: datetime | None = None
