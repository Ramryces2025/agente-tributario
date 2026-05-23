import pytest
from pydantic import ValidationError

from app.schemas.feedback import FeedbackRequest
from app.schemas.research import ResearchRunRequest


def test_feedback_rating_must_be_in_range() -> None:
    with pytest.raises(ValidationError):
        FeedbackRequest(
            episode_id="00000000-0000-0000-0000-000000000000",
            rating=6,
            comments=None,
            is_answer_useful=True,
            detected_hallucination=False,
        )


def test_research_goal_requires_min_length() -> None:
    with pytest.raises(ValidationError):
        ResearchRunRequest(goal="corto")
