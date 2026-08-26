import os
from unittest.mock import MagicMock, patch
import pytest
from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate

# Adjust the import path to match your module structure
from genai_papers_tool.initialize.init import (
    DEFAULT_CYPHER_TEMPLATE,
    PROMPT_NAME,
    _get_cypher_prompt,
    _get_graph,
    _get_llm,
)


load_dotenv()  # Load environment variables from .env file if present

@pytest.fixture(autouse=True)
def clear_caches():
    """Clear LRU cache before each test to guarantee test isolation."""
    _get_graph.cache_clear()
    _get_llm.cache_clear()


@patch("genai_papers_tool.initialize.init.Neo4jGraph")
def test_get_graph_caching_and_env_variables(mock_neo4j_graph, monkeypatch):
    """Test that _get_graph initializes Neo4jGraph with env vars and caches the result."""
    monkeypatch.setenv("GRAPH_URI", "bolt://localhost:7687")
    monkeypatch.setenv("GRAPH_USERNAME", "test_user")
    monkeypatch.setenv("GRAPH_PASSWORD", "test_password")

    mock_graph_instance = MagicMock()
    mock_neo4j_graph.return_value = mock_graph_instance

    # First call
    graph_1 = _get_graph()
    # Second call (should hit cache)
    graph_2 = _get_graph()

    assert graph_1 == graph_2 == mock_graph_instance
    mock_neo4j_graph.assert_called_once_with(
        url="bolt://localhost:7687",
        username="test_user",
        password="test_password",
    )


@patch("genai_papers_tool.initialize.init.ChatOpenAI")
def test_get_llm_caching_and_defaults(mock_chat_openai, monkeypatch):
    """Test that _get_llm uses environment variables/defaults and applies lru_cache."""
    monkeypatch.setenv("OLLAMA_MODEL", "gemma4:26b")
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
    monkeypatch.setenv("OPENAI_API_KEY", os.getenv("OPENAI_API_KEY", "test_api_key"))

    mock_llm_instance = MagicMock()
    mock_chat_openai.return_value = mock_llm_instance

    # First call
    llm_1 = _get_llm()
    # Second call
    llm_2 = _get_llm()

    assert llm_1 == llm_2 == mock_llm_instance
    mock_chat_openai.assert_called_once_with(
        model="gemma4:26b",
        base_url="http://localhost:11434/v1",
        api_key=os.getenv("OPENAI_API_KEY", "test_api_key"),
        temperature=0,
    )


@patch("genai_papers_tool.initialize.init.get_client")
def test_get_cypher_prompt_from_langfuse_success(mock_get_client):
    """Test fetching a versioned prompt successfully from Langfuse."""
    mock_langfuse = MagicMock()
    mock_get_client.return_value = mock_langfuse

    mock_langfuse_prompt = MagicMock()
    mock_langfuse_prompt.get_langchain_prompt.return_value = "Langfuse Cypher template: {question} {schema}"
    mock_langfuse.get_prompt.return_value = mock_langfuse_prompt

    prompt_template = _get_cypher_prompt(prompt_name="custom_prompt", label="production", version=2)

    mock_langfuse.get_prompt.assert_called_once_with("custom_prompt", "production", version=2)
    assert isinstance(prompt_template, PromptTemplate)
    assert prompt_template.template == "Langfuse Cypher template: {question} {schema}"
    assert prompt_template.metadata == {"langfuse_prompt": mock_langfuse_prompt}


@patch("genai_papers_tool.initialize.init.get_client")
def test_get_cypher_prompt_fallback_on_exception(mock_get_client):
    """Test falling back to DEFAULT_CYPHER_TEMPLATE when Langfuse raises an exception."""
    mock_langfuse = MagicMock()
    mock_get_client.return_value = mock_langfuse
    mock_langfuse.get_prompt.side_effect = Exception("Langfuse prompt not found")

    prompt_template = _get_cypher_prompt()

    assert isinstance(prompt_template, PromptTemplate)
    assert prompt_template.template == DEFAULT_CYPHER_TEMPLATE
