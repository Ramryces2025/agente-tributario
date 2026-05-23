from abc import ABC, abstractmethod

from app.schemas.feedback import PolicyListResponse


class RLPolicyService(ABC):
    @abstractmethod
    def choose_policy(self, requested_policy: str | None = None) -> dict:
        raise NotImplementedError

    @abstractmethod
    def list_policies(self) -> PolicyListResponse:
        raise NotImplementedError

    @abstractmethod
    def reset(self) -> dict[str, str]:
        raise NotImplementedError
