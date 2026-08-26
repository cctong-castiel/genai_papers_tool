import os
from unittest.mock import MagicMock, patch
import pytest
from dotenv import load_dotenv
from pydantic import BaseModel

# Adjust the import path to match your module location
from genai_papers_tool.core.llm.llm_processor import OpenAIProcessor

load_dotenv()  # Load environment variables from .env file if present


class SampleResponseFormat(BaseModel):
    answer: str


@pytest.fixture
def mock_dependencies():
    """Fixture to patch external OpenAI and Langfuse calls during initialization."""
    with patch("genai_papers_tool.core.llm.llm_processor.OpenAI") as mock_openai_cls, \
         patch("genai_papers_tool.core.llm.llm_processor.get_client") as mock_get_client, \
         patch("genai_papers_tool.core.llm.llm_processor.propagate_attributes") as mock_propagate:
        
        mock_openai_instance = MagicMock()
        mock_openai_cls.return_value = mock_openai_instance
        
        mock_langfuse_client = MagicMock()
        mock_get_client.return_value = mock_langfuse_client
        
        yield {
            "openai_cls": mock_openai_cls,
            "openai_instance": mock_openai_instance,
            "get_client": mock_get_client,
            "langfuse_client": mock_langfuse_client,
            "propagate": mock_propagate,
        }


def test_init_with_explicit_api_key(mock_dependencies):
    processor = OpenAIProcessor(
        base_url="http://localhost:11434/v1",
        model_name="gemma4:26b",
        api_key=os.getenv("OPENAI_API_KEY", "test_api_key")
    )

    assert processor.model_name == "gemma4:26b"
    mock_dependencies["openai_cls"].assert_called_once_with(
        base_url="http://localhost:11434/v1",
        api_key=os.getenv("OPENAI_API_KEY", "test_api_key")
    )


def test_init_with_env_api_key(mock_dependencies, monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "env_secret_key")

    processor = OpenAIProcessor(
        base_url="http://localhost:11434/v1",
        model_name="gemma4:26b"
    )

    mock_dependencies["openai_cls"].assert_called_once_with(
        base_url="http://localhost:11434/v1",
        api_key=os.getenv("OPENAI_API_KEY", "test_api_key")
    )


def test_init_raises_value_error_missing_key(mock_dependencies, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    with pytest.raises(ValueError, match="api_key must be provided"):
        OpenAIProcessor(
            base_url="http://localhost:11434/v1",
            model_name="gemma4:26b",
            api_key=None
        )


def test_chat_completion_success(mock_dependencies):
    # Setup OpenAI response mock
    mock_choice = MagicMock()
    mock_choice.message.content = "Paris"
    mock_response = MagicMock()
    mock_response.choices = [mock_choice]
    
    mock_openai = mock_dependencies["openai_instance"]
    mock_openai.chat.completions.parse.return_value = mock_response

    processor = OpenAIProcessor(
        base_url="http://localhost:11434/v1",
        model_name="gemma4:26b",
        api_key=os.getenv("OPENAI_API_KEY", "test_api_key")
    )

    prompt = "What is the capital of France?"
    result = processor.chat_completion(prompt, response_format=SampleResponseFormat)

    # Assert API call structure
    mock_openai.chat.completions.parse.assert_called_once_with(
        model="gemma4:26b",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompt},
        ],
        name="ollama-chat-completion",
        response_format=SampleResponseFormat,
    )

    # Assert Langfuse trace updates
    mock_langfuse = mock_dependencies["langfuse_client"]
    mock_langfuse.update_current_span.assert_any_call(input={"prompt": prompt})
    mock_langfuse.update_current_span.assert_any_call(output={"response": "Paris"})

    assert result == mock_response


def test_chat_completion_empty_choices(mock_dependencies):
    # Setup mock response when choices is empty
    mock_response = MagicMock()
    mock_response.choices = []
    
    mock_openai = mock_dependencies["openai_instance"]
    mock_openai.chat.completions.parse.return_value = mock_response

    processor = OpenAIProcessor(
        base_url="http://localhost:11434/v1",
        model_name="gemma4:26b",
        api_key=os.getenv("OPENAI_API_KEY", "test_api_key")
    )

    result = processor.chat_completion("Test prompt")

    mock_langfuse = mock_dependencies["langfuse_client"]
    mock_langfuse.update_current_span.assert_any_call(output={"response": None})
    assert result == mock_response