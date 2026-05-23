from abc import ABC, abstractmethod

from app.schemas.feedback import FeedbackRequest, FeedbackResponse


class FeedbackService(ABC):
    @abstractmethod
    def submit(self, payload: FeedbackRequest) -> FeedbackResponse:
        raise NotImplementedError
