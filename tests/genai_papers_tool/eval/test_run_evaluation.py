import json
import pytest
from unittest.mock import MagicMock, patch
from genai_papers_tool.eval.run_evaluation import run_prompt_experiment


@pytest.fixture
def mock_dataset_item():
    item = MagicMock()
    item.id = "item_1"
    item.input = "What papers mention Knowledge Base?"
    item.expected_output = "MATCH (n:Paper) WHERE n.title CONTAINS 'Knowledge Base' RETURN n"
    return item


@patch("genai_papers_tool.eval.run_evaluation.openai_client")
@patch("genai_papers_tool.eval.run_evaluation.langfuse_client")
@patch("genai_papers_tool.eval.run_evaluation._cosine_similarity_cypher")
def test_run_prompt_experiment_success(
    mock_cosine_sim, mock_langfuse, mock_openai, mock_dataset_item
):
    # Setup Langfuse dataset and prompt mocks
    dataset = MagicMock()
    dataset.items = [mock_dataset_item]
    mock_langfuse.get_dataset.return_value = dataset

    prompt_obj = MagicMock()
    prompt_obj.compile.return_value = "Compiled prompt"
    mock_langfuse.get_prompt.return_value = prompt_obj

    mock_langfuse.get_current_trace_id.return_value = "trace_abc"
    mock_langfuse.get_current_observation_id.return_value = "obs_abc"

    # Setup OpenAI processor mock response
    mock_completion = MagicMock()
    mock_completion.choices = [
        MagicMock(message=MagicMock(content=json.dumps({"query": "MATCH (n) RETURN n"})))
    ]
    mock_openai.chat_completion.return_value = mock_completion

    # Setup similarity metric mock
    mock_cosine_sim.return_value = 0.9

    # Run function under test
    run_prompt_experiment(
        dataset_name="test_dataset",
        prompt_name="test_prompt",
        prompt_version=1
    )

    # Assertions
    mock_langfuse.get_dataset.assert_called_once_with(name="test_dataset")
    mock_langfuse.get_prompt.assert_called_once_with(name="test_prompt", version=1)

    mock_openai.chat_completion.assert_called_once()
    mock_cosine_sim.assert_called_once_with("MATCH (n) RETURN n", mock_dataset_item.expected_output)

    mock_langfuse.update_current_generation.assert_called_once_with(
        input=mock_dataset_item.input,
        output="MATCH (n) RETURN n",
        metadata={"model": "gemma4:26b", "prompt_version": 1}
    )

    mock_langfuse.create_score.assert_called_once_with(
        name="cypher_query_corretness",
        value=True,
        comment=f"Expected: {mock_dataset_item.expected_output}, Got: MATCH (n) RETURN n",
        trace_id="trace_abc",
        observation_id="obs_abc"
    )
    mock_langfuse.flush.assert_called_once()


@patch("genai_papers_tool.eval.run_evaluation.openai_client")
@patch("genai_papers_tool.eval.run_evaluation.langfuse_client")
@patch("genai_papers_tool.eval.run_evaluation._cosine_similarity_cypher")
def test_run_prompt_experiment_handles_empty_output(
    mock_cosine_sim, mock_langfuse, mock_openai, mock_dataset_item
):
    dataset = MagicMock()
    dataset.items = [mock_dataset_item]
    mock_langfuse.get_dataset.return_value = dataset

    prompt_obj = MagicMock()
    prompt_obj.compile.return_value = "Compiled prompt"
    mock_langfuse.get_prompt.return_value = prompt_obj

    # Setup OpenAI mock returning empty string
    mock_completion = MagicMock()
    mock_completion.choices = [MagicMock(message=MagicMock(content=""))]
    mock_openai.chat_completion.return_value = mock_completion

    mock_cosine_sim.return_value = 0.0

    run_prompt_experiment("test_dataset", "test_prompt", 1)

    # Verify fallback query extraction on empty output
    mock_cosine_sim.assert_called_once_with("", mock_dataset_item.expected_output)
    mock_langfuse.create_score.assert_called_once_with(
        name="cypher_query_corretness",
        value=False,
        comment=f"Expected: {mock_dataset_item.expected_output}, Got: ",
        trace_id=mock_langfuse.get_current_trace_id(),
        observation_id=mock_langfuse.get_current_observation_id()
    )