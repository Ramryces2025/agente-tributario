from abc import ABC, abstractmethod

from app.schemas.research import RagQueryRequest, RagQueryResponse


class RagService(ABC):
    @abstractmethod
    def answer_question(self, payload: RagQueryRequest) -> RagQueryResponse:
        raise NotImplementedError
