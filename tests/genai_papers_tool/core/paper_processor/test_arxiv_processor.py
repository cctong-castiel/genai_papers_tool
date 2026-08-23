import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime
import arxiv
from genai_papers_tool.core.paper_processor.arxiv_processor import ArxivProcessor

@pytest.fixture
def mock_db():
    return MagicMock()

@pytest.fixture
def mock_graph_db():
    return MagicMock()

@pytest.fixture
def processor(mock_db, mock_graph_db):
    return ArxivProcessor(db_manager=mock_db, graph_db_manager=mock_graph_db)

def test_fetch_paper(processor):
    query = "deep learning"
    sort_by = arxiv.SortCriterion.Relevance
    limit = 5
    
    with patch('arxiv.Search') as mock_search:
        processor.fetch_paper(query, sort_by, limit=limit)
        mock_search.assert_called_once_with(
            query=query,
            sort_by=sort_by,
            max_results=limit
        )

def test_save_to_db(processor, mock_db):
    metadata = {
        "paper_id": "1234.5678",
        "title": "Test Paper",
        "authors": ["Author A", "Author B"],
        "updated_timestamp": datetime(2024, 1, 1),
        "published_timestamp": datetime(2024, 1, 1),
        "summary": "Summary",
        "comment": "Comment",
        "primary_category": "cs.AI",
        "pdf_url": "http://example.com/pdf",
        "download_date": datetime(2024, 1, 1)
    }
    
    processor.save_to_db(metadata)
    
    mock_db.add_paper.assert_called_once_with(
        paper_id="1234.5678",
        title="Test Paper",
        authors="Author A, Author B",
        updated_timestamp="2024-01-01T00:00:00",
        published_timestamp="2024-01-01T00:00:00",
        summary="Summary",
        comment="Comment",
        primary_category="cs.AI",
        pdf_url="http://example.com/pdf",
        date=datetime(2024, 1, 1)
    )

def test_save_to_graph_db(processor, mock_graph_db):
    metadata = {
        "paper_id": "1234.5678",
        "title": "Test Paper",
        "authors": ["Author A", "Author B"],
        "updated_timestamp": datetime(2024, 1, 1),
        "published_timestamp": datetime(2024, 1, 1),
        "summary": "Summary",
        "comment": "Comment",
        "primary_category": "cs.AI",
        "pdf_url": "http://example.com/pdf"
    }
    
    # Mock get_node_id to return a dummy ID
    mock_graph_db.get_node_id.return_value = "paper-node-id"
    
    processor.save_to_graph_db(metadata)
    
    # Check if Paper node was created
    mock_graph_db.create_node.assert_any_call(
        label="Paper",
        properties={
            "paper_id": "1234.5678",
            "title": "Test Paper",
            "updated_timestamp": "2024-01-01T00:00:00",
            "published_timestamp": "2024-01-01T00:00:00",
            "summary": "Summary",
            "comment": "Comment",
            "primary_category": "cs.AI",
            "pdf_url": "http://example.com/pdf",
        }
    )
    
    # Check if Author nodes were created
    mock_graph_db.create_node.assert_any_call(label="Author", properties={"name": "Author A"})
    mock_graph_db.create_node.assert_any_call(label="Author", properties={"name": "Author B"})
    
    # Check if get_node_id was called for the paper
    mock_graph_db.get_node_id.assert_any_call(label="Paper", property_key="title", property_value="Test Paper")


def test_generate_metadata_processes_new_paper(processor, mock_db, mock_graph_db):
    author_1 = MagicMock()
    author_1.name = "Alice Smith"
    author_2 = MagicMock()
    author_2.name = "Bob Jones"

    mock_paper = MagicMock()
    mock_paper.entry_id = "http://arxiv.org/abs/2401.00001v1"
    mock_paper.title = "Graph Neural Networks"
    mock_paper.authors = [author_1, author_2]
    mock_paper.updated = datetime(2024, 1, 2, 12, 0, 0)
    mock_paper.published = datetime(2024, 1, 1, 12, 0, 0)
    mock_paper.summary = "Summary text"
    mock_paper.comment = "10 pages"
    mock_paper.primary_category = "cs.AI"
    mock_paper.pdf_url = "http://arxiv.org/pdf/2401.00001v1"
    mock_paper.download_date = datetime.now()

    # Run generate_metadata
    with patch.object(processor, "save_to_db") as mock_save_db, \
         patch.object(processor, "save_to_graph_db") as mock_save_graph:

        # mock the db_manager return to False
        mock_db.is_paper_in_db.return_value = False
    
        # Mock client.results to return our paper inside the search loop
        mock_search = MagicMock()
        processor.client.results = MagicMock(return_value=[mock_paper])

        # Execute generate_metadata
        metadata_list = processor.generate_metadata(mock_search)
