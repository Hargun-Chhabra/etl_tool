from abc import ABC, abstractmethod
class TaskStrategy(ABC):
    @abstractmethod
    async def execute(self, context: dict):
        """The core logic for the task"""
        pass
    async def save():
        pass
