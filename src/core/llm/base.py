from abc import ABC, abstractmethod

class BaseLLM(ABC):
    
    @abstractmethod
    def chat_completion(self, prompts: str) -> str:
        pass