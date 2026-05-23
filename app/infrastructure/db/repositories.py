from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import DomainError
from app.infrastructure.db.models import (
    AgentStepModel,
    DocumentChunkModel,
    DocumentModel,
    EpisodeModel,
    FeedbackModel,
    PolicyStatsModel,
)


class DocumentRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_source_url(self, source_url: str) -> DocumentModel | None:
        return self.db.scalar(select(DocumentModel).where(DocumentModel.source_url == source_url))

    def create(self, *, title: str, source_url: str | None, document_type: str, metadata: dict) -> DocumentModel:
        document = DocumentModel(
            title=title,
            source_url=source_url,
            document_type=document_type,
            extra_metadata=metadata,
        )
        self.db.add(document)
        self.db.flush()
        return document

    def update_chunks_count(self, document: DocumentModel, chunks_count: int) -> None:
        document.chunks_count = chunks_count
        self.db.add(document)
        self.db.flush()

    def add_chunks(self, chunks: Sequence[DocumentChunkModel]) -> None:
        self.db.add_all(list(chunks))
        self.db.flush()

    def list_all(self) -> list[DocumentModel]:
        return list(self.db.scalars(select(DocumentModel).order_by(DocumentModel.created_at.desc())).all())

    def get(self, document_id: UUID) -> DocumentModel:
        document = self.db.get(DocumentModel, document_id)
        if not document:
            raise DomainError("Documento no encontrado.", status_code=404)
        return document

    def delete(self, document: DocumentModel) -> None:
        self.db.delete(document)
        self.db.flush()

    def chunks_by_document(self, document_id: UUID) -> list[DocumentChunkModel]:
        stmt = (
            select(DocumentChunkModel)
            .where(DocumentChunkModel.document_id == document_id)
            .order_by(DocumentChunkModel.chunk_index.asc())
        )
        return list(self.db.scalars(stmt).all())


class EpisodeRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, *, goal: str, status: str, policy_used: str, plan: list[str]) -> EpisodeModel:
        episode = EpisodeModel(goal=goal, status=status, policy_used=policy_used, plan=plan)
        self.db.add(episode)
        self.db.flush()
        return episode

    def add_step(self, episode_id: UUID, **kwargs) -> AgentStepModel:
        step = AgentStepModel(episode_id=episode_id, **kwargs)
        self.db.add(step)
        self.db.flush()
        return step

    def finalize(self, episode: EpisodeModel, *, final_answer: str, status: str) -> EpisodeModel:
        from datetime import datetime, timezone

        episode.final_answer = final_answer
        episode.status = status
        episode.completed_at = datetime.now(timezone.utc)
        self.db.add(episode)
        self.db.flush()
        return episode

    def list_paginated(self, limit: int, offset: int) -> tuple[list[EpisodeModel], int]:
        items = list(
            self.db.scalars(
                select(EpisodeModel)
                .order_by(EpisodeModel.created_at.desc())
                .offset(offset)
                .limit(limit)
            ).all()
        )
        total = self.db.scalar(select(func.count()).select_from(EpisodeModel)) or 0
        return items, total

    def get(self, episode_id: UUID) -> EpisodeModel:
        episode = self.db.get(EpisodeModel, episode_id)
        if not episode:
            raise DomainError("Episodio no encontrado.", status_code=404)
        return episode

    def steps(self, episode_id: UUID) -> list[AgentStepModel]:
        return list(
            self.db.scalars(
                select(AgentStepModel)
                .where(AgentStepModel.episode_id == episode_id)
                .order_by(AgentStepModel.step_number.asc())
            ).all()
        )


class FeedbackRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, **kwargs) -> FeedbackModel:
        feedback = FeedbackModel(**kwargs)
        self.db.add(feedback)
        self.db.flush()
        return feedback


class PolicyStatsRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_name(self, policy_name: str) -> PolicyStatsModel | None:
        return self.db.scalar(select(PolicyStatsModel).where(PolicyStatsModel.policy_name == policy_name))

    def list_all(self) -> list[PolicyStatsModel]:
        return list(self.db.scalars(select(PolicyStatsModel).order_by(PolicyStatsModel.policy_name.asc())).all())

    def upsert_usage(self, policy_name: str, parameters: dict) -> PolicyStatsModel:
        policy = self.get_by_name(policy_name)
        if not policy:
            policy = PolicyStatsModel(
                policy_name=policy_name,
                parameters=parameters,
                times_used=0,
                total_reward=0.0,
                average_reward=0.0,
            )
        policy.times_used += 1
        policy.parameters = parameters
        self.db.add(policy)
        self.db.flush()
        return policy

    def register_reward(self, policy_name: str, reward: float) -> PolicyStatsModel:
        policy = self.get_by_name(policy_name)
        if not policy:
            raise DomainError("Política no encontrada.", status_code=404)
        policy.total_reward += reward
        policy.average_reward = policy.total_reward / max(policy.times_used, 1)
        self.db.add(policy)
        self.db.flush()
        return policy

    def reset(self) -> None:
        for policy in self.list_all():
            policy.times_used = 0
            policy.total_reward = 0.0
            policy.average_reward = 0.0
            self.db.add(policy)
        self.db.flush()
