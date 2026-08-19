import pytest
from pydantic import ValidationError

from genai_papers_tool.eval.schemas.schema import GraphQueryResponse


def test_graph_query_response_valid_instantiation():
    query_text = "MATCH (n:Paper) RETURN n"
    response = GraphQueryResponse(query=query_text)
    
    assert response.query == query_text


def test_graph_query_response_serialization():
    query_text = "MATCH (p:Paper) WHERE p.title CONTAINS 'GraphRAG' RETURN p"
    response = GraphQueryResponse(query=query_text)
    
    # Test dictionary export
    assert response.model_dump() == {"query": query_text}
    
    # Test JSON deserialization
    json_data = f'{{"query": "{query_text}"}}'
    parsed_response = GraphQueryResponse.model_validate_json(json_data)
    assert parsed_response.query == query_text


def test_graph_query_response_missing_field():
    # Expect ValidationError when 'query' is missing
    with pytest.raises(ValidationError):
        GraphQueryResponse()


def test_graph_query_response_invalid_type():
    # Pydantic attempts type coercion for non-string primitives where possible,
    # but complex objects/lists should raise a ValidationError
    with pytest.raises(ValidationError):
        GraphQueryResponse(query=["MATCH (n) RETURN n"])