import random

from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.exceptions import DomainError
from app.domain.services.feedback_service import FeedbackService
from app.domain.services.rl_policy_service import RLPolicyService
from app.infrastructure.db.repositories import EpisodeRepository, FeedbackRepository, PolicyStatsRepository
from app.schemas.feedback import FeedbackRequest, FeedbackResponse, PolicyListResponse

DEFAULT_POLICIES = {
    "deep_retrieval": {"rag_top_k": 10, "planning_depth": 5, "refinement_enabled": True},
    "fast_answer": {"rag_top_k": 4, "planning_depth": 3, "refinement_enabled": False},
    "balanced": {"rag_top_k": 6, "planning_depth": 4, "refinement_enabled": True},
}


def calculate_reward(rating: int, is_answer_useful: bool, detected_hallucination: bool) -> float:
    citation_quality_score = 0.8 if is_answer_useful else 0.2
    answer_completeness_score = 1.0 if is_answer_useful else 0.4
    hallucination_penalty = 2.0 if detected_hallucination else 0.0
    return round(rating + citation_quality_score + answer_completeness_score - hallucination_penalty, 2)


class PolicyService(RLPolicyService):
    def __init__(self, db: Session, settings: Settings) -> None:
        self.db = db
        self.settings = settings
        self.repository = PolicyStatsRepository(db)
        self.epsilon = 0.15
        self._seed_policies()

    def _seed_policies(self) -> None:
        changed = False
        for name, parameters in DEFAULT_POLICIES.items():
            if not self.repository.get_by_name(name):
                self.repository.upsert_usage(name, parameters)
                policy = self.repository.get_by_name(name)
                if policy:
                    policy.times_used = 0
                changed = True
        if changed:
            self.db.commit()

    def choose_policy(self, requested_policy: str | None = None) -> dict:
        if requested_policy:
            if requested_policy not in DEFAULT_POLICIES:
                raise DomainError("Política no soportada.", status_code=400)
            policy = self.repository.upsert_usage(requested_policy, DEFAULT_POLICIES[requested_policy])
            self.db.commit()
            return {"policy_name": policy.policy_name, **policy.parameters}

        policies = self.repository.list_all()
        if not policies:
            selected = self.settings.agent_default_policy
        elif self.settings.rl_enabled and random.random() < self.epsilon:
            selected = random.choice(policies).policy_name
        else:
            selected = max(policies, key=lambda item: item.average_reward).policy_name

        policy = self.repository.upsert_usage(selected, DEFAULT_POLICIES[selected])
        self.db.commit()
        return {"policy_name": policy.policy_name, **policy.parameters}

    def list_policies(self) -> PolicyListResponse:
        return PolicyListResponse(items=self.repository.list_all())

    def reset(self) -> dict[str, str]:
        self.repository.reset()
        self.db.commit()
        return {"status": "reset_completed"}


class EpisodeFeedbackService(FeedbackService):
    def __init__(self, db: Session, settings: Settings) -> None:
        self.db = db
        self.episode_repository = EpisodeRepository(db)
        self.feedback_repository = FeedbackRepository(db)
        self.policy_repository = PolicyStatsRepository(db)
        self.policy_service = PolicyService(db, settings)

    def submit(self, payload: FeedbackRequest) -> FeedbackResponse:
        episode = self.episode_repository.get(payload.episode_id)
        reward = calculate_reward(
            rating=payload.rating,
            is_answer_useful=payload.is_answer_useful,
            detected_hallucination=payload.detected_hallucination,
        )
        feedback = self.feedback_repository.create(
            episode_id=payload.episode_id,
            rating=payload.rating,
            comments=payload.comments,
            is_answer_useful=payload.is_answer_useful,
            detected_hallucination=payload.detected_hallucination,
            reward=reward,
        )
        self.policy_repository.register_reward(episode.policy_used, reward)
        self.db.commit()
        return FeedbackResponse(
            feedback_id=feedback.id,
            episode_id=payload.episode_id,
            reward=reward,
            policy_updated=True,
        )
