"""Graph Cypher QA pipeline with Langfuse tracing."""

from __future__ import annotations

import os

from dotenv import load_dotenv

# Load credentials before any Langfuse client initialization.
load_dotenv(override=True)

from langchain_neo4j import GraphCypherQAChain
from langfuse import observe, propagate_attributes
from langfuse.langchain import CallbackHandler
from langfuse import get_client

from genai_papers_tool.initialize.init import _get_cypher_prompt, _get_graph, _get_llm


@observe(name="answer-graph-question", capture_input=False, capture_output=False)
def run_graph_qa_chain(question: str, version: int = 1) -> str:
    """
    Answer a natural-language question against Neo4j with Langfuse tracing.

    Args:
        question: Natural language question about the graph.
        version: Version of the prompt to use.

    Returns:
        Natural language answer grounded in graph query results.
    """
    langfuse = get_client()
    # Explicit root I/O keeps the trace readable and avoids dumping internals.
    langfuse.update_current_span(input={"question": question})

    with propagate_attributes(
        trace_name="answer-graph-question",
        tags=["graph-qa"],
        metadata={"feature": "graph-qa"},
        environment=os.getenv("LANGFUSE_TRACING_ENVIRONMENT", "development"),
    ):
        # Create handler inside the active observation so spans nest correctly.
        langfuse_handler = CallbackHandler()
        chain = GraphCypherQAChain.from_llm(
            cypher_llm=_get_llm(),
            qa_llm=_get_llm(),
            graph=_get_graph(),
            cypher_prompt=_get_cypher_prompt(version=version),
            verbose=True,
            allow_dangerous_requests=True,
        )
        response = chain.invoke(
            {"query": question},
            config={
                "callbacks": [langfuse_handler],
                "run_name": "graph-cypher-qa",
                "metadata": {"langfuse_tags": ["graph-qa"]},
            },
        )
        answer = response["result"] if isinstance(response, dict) else str(response)
        langfuse.update_current_span(output={"answer": answer})
        return answer


if __name__ == "__main__":
    example_question = "What are the top 5 papers on deep learning?"
    version = 2
    result = run_graph_qa_chain(example_question, version=version)
    print(f"Answer: {result}")
    get_client().flush()
