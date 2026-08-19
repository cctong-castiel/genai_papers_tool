import pytest

from genai_papers_tool.utils.utils import (
    _cosine_similarity_cypher,
    _extract_cypher_query,
    _normalize_cypher_query,
    get_item_id,
)


def test_extract_cypher_query():
    # Test empty input
    assert _extract_cypher_query("") == ""
    assert _extract_cypher_query(None) == ""

    # Test markdown block stripping
    code_block = "```cypher\nMATCH (p:Paper) RETURN p\n```"
    assert _extract_cypher_query(code_block) == "MATCH (p:Paper) RETURN p"

    # Test prefix stripping
    prefixed = "cypher: MATCH (n) RETURN n"
    assert _extract_cypher_query(prefixed) == "MATCH (n) RETURN n"

    # Test regex MATCH extraction from conversational wrapper
    conversational = "Here is the query you requested:\nMATCH (a:Author)-[:AUTHORED]->(p:Paper) RETURN a"
    assert (
        _extract_cypher_query(conversational)
        == "MATCH (a:Author)-[:AUTHORED]->(p:Paper) RETURN a"
    )


def test_normalize_cypher_query():
    assert _normalize_cypher_query("") == ""
    assert _normalize_cypher_query(None) == ""

    # Test normalization: lowercasing, special char removal, whitespace collapsing
    query = "  MATCH (p:Paper)   WHERE p.title = 'Deep Learning' RETURN p;  "
    expected = "match p paper where p title deep learning return p"
    assert _normalize_cypher_query(query) == expected


def test_cosine_similarity_cypher():
    # Empty query comparison
    assert _cosine_similarity_cypher("", "MATCH (n) RETURN n") == 0.0

    # Identical queries (exact match)
    q1 = "MATCH (p:Paper) RETURN p"
    assert pytest.approx(_cosine_similarity_cypher(q1, q1), 0.001) == 1.0

    # Similar queries
    q2 = "MATCH (p:Paper) WHERE p.year = 2024 RETURN p"
    similarity = _cosine_similarity_cypher(q1, q2)
    assert 0.0 < similarity < 1.0

    # Completely non-overlapping queries
    q3 = "CREATE (n:Person {name: 'Alice'})"
    q4 = "DELETE m"
    assert _cosine_similarity_cypher(q3, q4) == 0.0


def test_get_item_id():
    dataset_name = "arxiv_dataset"
    question = "What is GraphRAG?"

    # Consistency check
    id1 = get_item_id(dataset_name, question)
    id2 = get_item_id(dataset_name, question)
    assert id1 == id2
    assert len(id1) == 64  # SHA256 hex digest length

    # Different inputs yield different IDs
    id3 = get_item_id(dataset_name, "Different question")
    assert id1 != id3
