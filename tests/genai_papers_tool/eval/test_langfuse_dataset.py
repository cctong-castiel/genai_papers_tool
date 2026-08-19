import json
import pytest
from unittest.mock import MagicMock, mock_open, patch
from genai_papers_tool.eval.langfuse_dataset import create_langfuse_dataset, get_langfuse_dataset


@pytest.fixture
def sample_dataset_json():
    return [
        {"question": "What is GraphRAG?", "answer": "GraphRAG is a retrieval method using knowledge graphs."},
        {"question": "How to query Neo4j?", "answer": "Use Cypher queries."}
    ]


@patch("genai_papers_tool.eval.langfuse_dataset.langfuse")
@patch("genai_papers_tool.eval.langfuse_dataset.get_item_id")
def test_create_langfuse_dataset_success(mock_get_item_id, mock_langfuse, sample_dataset_json):
    mock_get_item_id.side_effect = ["id_1", "id_2"]
    json_data = json.dumps(sample_dataset_json)

    with patch("builtins.open", mock_open(read_data=json_data)):
        create_langfuse_dataset(
            data_path="/mock/path/data.json",
            dataset_name="arxiv_dataset",
            metadata={"source": "arxiv", "type": "academic_papers"}
        )

    # Assert dataset creation call
    mock_langfuse.create_dataset.assert_called_once_with(name="arxiv_dataset")

    # Assert item creation calls
    assert mock_langfuse.create_dataset_item.call_count == 2
    mock_langfuse.create_dataset_item.assert_any_call(
        id="id_1",
        dataset_name="arxiv_dataset",
        input="What is GraphRAG?",
        expected_output="GraphRAG is a retrieval method using knowledge graphs.",
        metadata={"source": "arxiv", "type": "academic_papers"}
    )


@patch("genai_papers_tool.eval.langfuse_dataset.langfuse")
def test_create_langfuse_dataset_handles_creation_error(mock_langfuse, sample_dataset_json):
    # Simulate exception when dataset already exists
    mock_langfuse.create_dataset.side_effect = Exception("Dataset already exists")
    json_data = json.dumps(sample_dataset_json)

    with patch("builtins.open", mock_open(read_data=json_data)):
        create_langfuse_dataset(
            data_path="/mock/path/data.json",
            dataset_name="arxiv_dataset",
            metadata={"source": "arxiv"}
        )

    # Should safely proceed to create individual dataset items
    assert mock_langfuse.create_dataset_item.call_count == 2


@patch("genai_papers_tool.eval.langfuse_dataset.langfuse")
def test_get_langfuse_dataset_success(mock_langfuse):
    mock_dataset = MagicMock()
    mock_langfuse.get_dataset.return_value = mock_dataset

    result = get_langfuse_dataset("arxiv_dataset")

    mock_langfuse.get_dataset.assert_called_once_with(name="arxiv_dataset")
    assert result == mock_dataset


@patch("genai_papers_tool.eval.langfuse_dataset.langfuse")
def test_get_langfuse_dataset_failure(mock_langfuse):
    mock_langfuse.get_dataset.side_effect = Exception("Dataset not found")

    result = get_langfuse_dataset("non_existent_dataset")

    assert result is None