from datetime import datetime
from unittest.mock import MagicMock, patch

import pytest

from genai_papers_tool.pipelines.data_preparation_n8n import prepare_data


@pytest.fixture
def mock_arxiv_result():
    result = MagicMock()
    result.entry_id = "http://arxiv.org/abs/2401.00001v1"
    result.title = "Sample Paper"
    author = MagicMock()
    author.name = "John Doe"
    result.authors = [author]
    result.summary = "A sample paper summary."
    result.pdf_url = "http://arxiv.org/pdf/2401.00001v1"
    result.published = datetime(2024, 1, 1)
    return result


@patch("genai_papers_tool.pipelines.data_preparation_n8n.PaperDatabase")
@patch("genai_papers_tool.pipelines.data_preparation_n8n.GraphDB")
@patch("genai_papers_tool.pipelines.data_preparation_n8n.ArxivProcessor")
@patch("genai_papers_tool.pipelines.data_preparation_n8n.ENV")
def test_prepare_data_with_generate_metadata(
    mock_env, mock_arxiv_processor_cls, mock_graph_db_cls, mock_paper_db_cls
):
    # Setup ENV mock values
    mock_env.TABLE_NAME = "test_table"
    mock_env.GRAPH_USERNAME = "user"
    mock_env.GRAPH_PASSWORD = "pass"
    mock_env.GRAPH_URI = "bolt://localhost:7687"

    # Setup ArxivProcessor mock with generate_metadata support
    mock_processor = MagicMock()
    mock_processor.fetch_paper.return_value = ["mock_result"]
    mock_processor.generate_metadata.return_value = [
        {"paper_id": "2401.00001", "title": "Sample Paper"}
    ]
    mock_arxiv_processor_cls.return_value = mock_processor

    results = prepare_data(paper_type="deep learning", limit=3)

    assert len(results) == 1
    assert results[0]["paper_id"] == "2401.00001"
    mock_processor.fetch_paper.assert_called_once()
    mock_processor.generate_metadata.assert_called_once_with(["mock_result"])


@patch("genai_papers_tool.pipelines.data_preparation_n8n.PaperDatabase")
@patch("genai_papers_tool.pipelines.data_preparation_n8n.GraphDB")
@patch("genai_papers_tool.pipelines.data_preparation_n8n.ArxivProcessor")
@patch("genai_papers_tool.pipelines.data_preparation_n8n.ENV")
def test_prepare_data_attribute_error_fallback(
    mock_env,
    mock_arxiv_processor_cls,
    mock_graph_db_cls,
    mock_paper_db_cls,
    mock_arxiv_result,
):
    mock_env.TABLE_NAME = "test_table"
    mock_env.GRAPH_USERNAME = "user"
    mock_env.GRAPH_PASSWORD = "pass"
    mock_env.GRAPH_URI = "bolt://localhost:7687"

    # Simulate processor without generate_metadata method
    mock_processor = MagicMock(spec=["fetch_paper"])
    mock_processor.fetch_paper.return_value = [mock_arxiv_result]
    mock_arxiv_processor_cls.return_value = mock_processor

    results = prepare_data(paper_type="reinforcement learning", limit=1)

    assert len(results) == 1
    assert results[0]["paper_id"] == "http://arxiv.org/abs/2401.00001v1"
    assert results[0]["title"] == "Sample Paper"
    assert results[0]["authors"] == ["John Doe"]
    assert results[0]["published"] == "2024-01-01T00:00:00"