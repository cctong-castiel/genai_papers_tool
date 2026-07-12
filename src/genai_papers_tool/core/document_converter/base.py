from abc import ABC, abstractmethod


class BaseDocumentConverter(ABC):

    @abstractmethod
    def export_to_markdown(self, source: str) -> str:
        pass