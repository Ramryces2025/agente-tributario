from fastapi import APIRouter, Depends

from app.api.dependencies import get_feedback_service
from app.application.use_cases.submit_feedback import EpisodeFeedbackService
from app.schemas.feedback import FeedbackRequest, FeedbackResponse

router = APIRouter()


@router.post("", response_model=FeedbackResponse, status_code=201)
def submit_feedback(
    payload: FeedbackRequest,
    service: EpisodeFeedbackService = Depends(get_feedback_service),
) -> FeedbackResponse:
    return service.submit(payload)
