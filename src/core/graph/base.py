from abc import ABC, abstractmethod

class BaseGraph(ABC):

    @abstractmethod
    def build_graph(self, data: list) -> None:
        pass

    @abstractmethod
    def query_graph(self, query: str) -> list:
        pass