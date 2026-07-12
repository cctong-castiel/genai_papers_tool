from abc import ABC, abstractmethod


class BasePaperDatabase(ABC):

    @abstractmethod
    def is_paper_downloaded(self, paper_id: str) -> bool:
        pass

    @abstractmethod
    def add_paper(self, paper_id: str, title: str, path: str, date) -> None:
        pass

    @abstractmethod
    def get_paper_info(self) -> dict:
        pass