from typing import Any
from pydantic import BaseModel
import logging
import os

from dotenv import load_dotenv

# Load credentials before Langfuse OpenAI instrumentation initializes.
load_dotenv(override=True)

from langfuse import get_client, observe, propagate_attributes
from langfuse.openai import OpenAI

from genai_papers_tool.core.llm.base import BaseLLM

logger = logging.getLogger(__name__)


class OpenAIProcessor(BaseLLM):
    def __init__(self, base_url: str, model_name: str, api_key: str | None = None):
        self.model_name = model_name
        resolved_key = api_key or os.getenv("OPENAI_API_KEY")
        if not resolved_key:
            raise ValueError(
                "api_key must be provided or OPENAI_API_KEY environment variable must be set."
            )
        # langfuse.openai.OpenAI drop-in captures model, tokens, and generations.
        self.client = OpenAI(base_url=base_url, api_key=resolved_key)

    @observe(name="complete-chat", capture_input=False, capture_output=False)
    def chat_completion(self, prompts: str, response_format: BaseModel | None = None) -> Any:
        """
        Process a prompt using the LLM model and return the generated response.

        :param prompts: The input prompt to be processed.
        :param response_format: The format to which the response should be structured.
        :return: The generated response from the LLM model.
        """
        langfuse = get_client()
        langfuse.update_current_span(input={"prompt": prompts})
        logger.info("Processing prompt: %s", prompts)

        with propagate_attributes(
            trace_name="complete-chat",
            tags=["llm-processor"],
            metadata={"feature": "chat-completion", "model": self.model_name},
            environment=os.getenv("LANGFUSE_TRACING_ENVIRONMENT", "development"),
        ):
            response = self.client.chat.completions.parse(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": prompts},
                ],
                name="ollama-chat-completion",
                response_format=response_format,
            )

        content = response.choices[0].message.content if response.choices else None
        langfuse.update_current_span(output={"response": content})
        return response


if __name__ == "__main__":
    openai_api_key = os.getenv("OPENAI_API_KEY", "ollama")
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
    model_name = os.getenv("OLLAMA_MODEL", "gemma4:26b")
    processor = OpenAIProcessor(
        base_url=base_url, model_name=model_name, api_key=openai_api_key
    )
    prompt = "What is the capital of France?"
    result = processor.chat_completion(prompt)
    print(result)
    get_client().flush()
