from abc import ABC, abstractmethod

from app.schemas.research import ResearchRunRequest, ResearchRunResponse


class AgentService(ABC):
    @abstractmethod
    def run(self, payload: ResearchRunRequest) -> ResearchRunResponse:
        raise NotImplementedError
