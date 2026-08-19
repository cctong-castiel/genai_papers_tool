from unittest.mock import MagicMock, patch

from genai_papers_tool.pipelines.graph_qa_chain import run_graph_qa_chain


@patch("genai_papers_tool.pipelines.graph_qa_chain.get_client")
@patch("genai_papers_tool.pipelines.graph_qa_chain._get_llm")
@patch("genai_papers_tool.pipelines.graph_qa_chain._get_graph")
@patch("genai_papers_tool.pipelines.graph_qa_chain._get_cypher_prompt")
@patch("genai_papers_tool.pipelines.graph_qa_chain.GraphCypherQAChain")
def test_run_graph_qa_chain_success(
    mock_qa_chain_cls,
    mock_get_prompt,
    mock_get_graph,
    mock_get_llm,
    mock_get_client,
):
    # Setup Langfuse mocks
    mock_langfuse = MagicMock()
    mock_get_client.return_value = mock_langfuse

    # Setup Chain mock
    mock_chain_instance = MagicMock()
    mock_chain_instance.invoke.return_value = {
        "result": "Deep learning is a subset of machine learning."
    }
    mock_qa_chain_cls.from_llm.return_value = mock_chain_instance

    question = "What is deep learning?"
    result = run_graph_qa_chain(question, version=2)

    # Assertions
    assert result == "Deep learning is a subset of machine learning."
    mock_get_prompt.assert_called_once_with(version=2)
    mock_langfuse.update_current_span.assert_any_call(input={"question": question})
    mock_langfuse.update_current_span.assert_any_call(
        output={"answer": "Deep learning is a subset of machine learning."}
    )
    mock_chain_instance.invoke.assert_called_once()


@patch("genai_papers_tool.pipelines.graph_qa_chain.get_client")
@patch("genai_papers_tool.pipelines.graph_qa_chain._get_llm")
@patch("genai_papers_tool.pipelines.graph_qa_chain._get_graph")
@patch("genai_papers_tool.pipelines.graph_qa_chain._get_cypher_prompt")
@patch("genai_papers_tool.pipelines.graph_qa_chain.GraphCypherQAChain")
def test_run_graph_qa_chain_string_response_fallback(
    mock_qa_chain_cls,
    mock_get_prompt,
    mock_get_graph,
    mock_get_llm,
    mock_get_client,
):
    mock_langfuse = MagicMock()
    mock_get_client.return_value = mock_langfuse

    # Mock chain returning a raw string instead of a dictionary
    mock_chain_instance = MagicMock()
    mock_chain_instance.invoke.return_value = "Direct string response"
    mock_qa_chain_cls.from_llm.return_value = mock_chain_instance

    result = run_graph_qa_chain("Test question")

    assert result == "Direct string response"
    mock_langfuse.update_current_span.assert_any_call(
        output={"answer": "Direct string response"}
    )