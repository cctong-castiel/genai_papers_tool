from unittest.mock import MagicMock, patch

import pytest

from genai_papers_tool.core.graph.graph_db import GraphDB


@pytest.fixture
def mock_driver_and_session():
    driver = MagicMock()
    session = MagicMock()
    
    # Wire session context manager
    driver.session.return_value.__enter__.return_value = session
    
    return driver, session


@pytest.fixture
def graph_db(mock_driver_and_session):
    driver, _ = mock_driver_and_session
    
    # Patch GraphDatabase.driver so GraphDB uses our mock driver
    with patch("neo4j.GraphDatabase.driver", return_value=driver):
        instance = GraphDB(uri="bolt://localhost:7687", auth=("user", "pass"))
        # Force assign in case GraphDB stores the driver directly
        instance.driver = driver
        yield instance


def test_enforce_uniqueness(graph_db, mock_driver_and_session):
    _, session = mock_driver_and_session
    graph_db.enforce_uniqueness("Paper", "paper_id")
    
    expected_query = "CREATE CONSTRAINT Paper_unique IF NOT EXISTS FOR (n:Paper) REQUIRE n.paper_id IS UNIQUE"
    session.run.assert_called_once_with(expected_query)


def test_get_node_id_found(graph_db, mock_driver_and_session):
    _, session = mock_driver_and_session
    mock_result = MagicMock()
    mock_result.single.return_value = {"node_id": "mock_node_id"}
    session.run.return_value = mock_result
    
    node_id = graph_db.get_node_id("Paper", "paper_id", "1234.5678")
    
    assert node_id == "mock_node_id"
    session.run.assert_called_once()


def test_get_node_id_not_found(graph_db, mock_driver_and_session):
    _, session = mock_driver_and_session
    mock_result = MagicMock()
    mock_result.single.return_value = None
    session.run.return_value = mock_result
    
    node_id = graph_db.get_node_id("Paper", "paper_id", "non_existent")
    
    assert node_id is None
    session.run.assert_called_once()


def test_create_node(graph_db, mock_driver_and_session):
    _, session = mock_driver_and_session
    properties = {"title": "Test Paper", "year": "2024"}
    
    graph_db.create_node("Paper", properties)
    
    assert session.run.called
    call_args, call_kwargs = session.run.call_args
    query = call_args[0]
    
    assert "Paper" in query
    # Check that parameters are passed via kwargs or inside dictionary
    if call_kwargs:
        assert call_kwargs.get("title") == "Test Paper" or call_kwargs.get("props", {}).get("title") == "Test Paper"


def test_create_relationship(graph_db, mock_driver_and_session):
    _, session = mock_driver_and_session
    
    graph_db.create_relationship("node-1", "node-2", "AUTHORED_BY")
    
    assert session.run.called
    call_args, _ = session.run.call_args
    query = call_args[0]
    assert "AUTHORED_BY" in query


def test_build_graph(graph_db, mock_driver_and_session):
    _, session = mock_driver_and_session
    query = "CREATE (n:Paper {title: 'Test'})"
    
    graph_db.build_graph(query)
    
    session.run.assert_called_once_with(query)


def test_query_graph(graph_db, mock_driver_and_session):
    _, session = mock_driver_and_session
    mock_record = {"paper_id": "1234.5678"}
    session.run.return_value = [mock_record]
    
    query = "MATCH (n:Paper) RETURN n.paper_id AS paper_id"
    results = graph_db.query_graph(query)
    
    session.run.assert_called_once_with(query)