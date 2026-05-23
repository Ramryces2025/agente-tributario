from abc import ABC, abstractmethod


class PlanningService(ABC):
    @abstractmethod
    def create_plan(self, goal: str) -> list[str]:
        raise NotImplementedError
