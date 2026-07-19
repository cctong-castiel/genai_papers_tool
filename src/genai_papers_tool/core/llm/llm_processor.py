from typing import Any
import logging
import os

from dotenv import load_dotenv
from openai import OpenAI

from genai_papers_tool.core.llm.base import BaseLLM

load_dotenv(override=True)

logger = logging.getLogger(__name__)

class OpenAIProcessor(BaseLLM):
    def __init__(self, base_url: str, model_name: str, api_key: str | None = None):
        self.model_name = model_name
        resolved_key = api_key or os.getenv("OPENAI_API_KEY")
        if not resolved_key:
            raise ValueError(
                "api_key must be provided or OPENAI_API_KEY environment variable must be set."
            )
        self.client = OpenAI(base_url=base_url, api_key=resolved_key)

    def chat_completion(self, prompts: str) -> Any:
        """
        Process a prompt using the LLM model and return the generated response.

        :param prompt (str): The input prompt to be processed.

        :return (str): The generated response from the LLM model.
        """
        logger.info(f"Processing prompt: {prompts}")
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompts}
        ]
        )
        return response
    

if __name__ == "__main__":
    load_dotenv()
    openai_api_key = os.getenv("OPENAI_API_KEY")
    base_url = "http://localhost:11434/v1"
    model_name = "gemma4:26b"
    processor = OpenAIProcessor(base_url=base_url, model_name=model_name, api_key=openai_api_key)
    prompt = "What is the capital of France?"
    result = processor.chat_completion(prompt)
    print(result)