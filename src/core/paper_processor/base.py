from abc import ABC, abstractmethod


class BasePaperProcessor(ABC):

    @abstractmethod
    def fetch_paper(self, query: str) -> list:
        pass