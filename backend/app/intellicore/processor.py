from abc import ABC, abstractmethod
from .models import InputContext, ProcessingResult


class AbstractProcessor(ABC):

    @abstractmethod
    def process(self, context: InputContext) -> ProcessingResult:
        pass

    @abstractmethod
    def get_name(self) -> str:
        pass
