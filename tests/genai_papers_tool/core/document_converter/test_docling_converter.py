from unittest.mock import MagicMock, patch
import pytest

from genai_papers_tool.core.document_converter.docling_converter import DoclingConverter  # Adjust import based on your module structure


@pytest.fixture
def mock_converter():
    """Fixture that mocks DocumentConverter and patches it during instantiation."""
    with patch("genai_papers_tool.core.document_converter.docling_converter.DocumentConverter") as mock_dc_class:
        mock_dc_instance = MagicMock()
        mock_dc_class.return_value = mock_dc_instance
        yield mock_dc_instance


def test_init(mock_converter):
    """Test that DoclingConverter initializes the underlying DocumentConverter."""
    converter_instance = DoclingConverter()

    # Ensure DocumentConverter was instantiated inside __init__
    assert converter_instance.converter == mock_converter


def test_export_to_markdown_success(mock_converter):
    """Test successful document conversion and markdown export."""
    # Setup mock result and document return values
    mock_result = MagicMock()
    mock_result.document.export_to_markdown.return_value = "# Sample Markdown Header\nSample content."
    mock_converter.convert.return_value = mock_result

    # Execute
    converter = DoclingConverter()
    source_url = "https://arxiv.org/pdf/2406.12120"
    result = converter.export_to_markdown(source_url)

    # Assertions
    mock_converter.convert.assert_called_once_with(source_url)
    mock_result.document.export_to_markdown.assert_called_once()
    assert result == "# Sample Markdown Header\nSample content."


def test_export_to_markdown_empty_source(mock_converter):
    """Test behavior when passed an empty string as source."""
    mock_result = MagicMock()
    mock_result.document.export_to_markdown.return_value = ""
    mock_converter.convert.return_value = mock_result

    converter = DoclingConverter()
    result = converter.export_to_markdown("")

    mock_converter.convert.assert_called_once_with("")
    assert result == ""


def test_export_to_markdown_raises_exception(mock_converter):
    """Test that exceptions raised by DocumentConverter propagate correctly."""
    mock_converter.convert.side_effect = ValueError("Invalid document source")

    converter = DoclingConverter()
    with pytest.raises(ValueError, match="Invalid document source"):
        converter.export_to_markdown("invalid_path.pdf")