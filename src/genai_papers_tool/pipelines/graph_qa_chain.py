"""Graph Cypher QA pipeline with Langfuse tracing."""

from __future__ import annotations

import os
import re
from functools import lru_cache

from dotenv import load_dotenv

# Load credentials before any Langfuse client initialization.
load_dotenv(override=True)

from langchain_core.prompts import PromptTemplate
from langchain_neo4j import GraphCypherQAChain, Neo4jGraph
from langchain_openai import ChatOpenAI
from langfuse import get_client, observe, propagate_attributes
from langfuse.langchain import CallbackHandler

DEFAULT_CYPHER_TEMPLATE = """Task: Generate Cypher to query a Neo4j graph database.
Instructions:
Use only the relationship types and properties provided in the schema.
Do not use any other relationship types or properties that are not provided.
Schema:
{schema}
Note: Do not include any explanations or apologies in your responses.
Do not respond to any questions that might ask anything else than for you to construct a Cypher statement.
Do not include any text except the generated Cypher statement.

The question is:
{question}"""

PROMPT_NAME = "graph_qa_prompt"
PROMPT_LABEL = os.getenv("LANGFUSE_PROMPT_LABEL", "development")


@lru_cache(maxsize=1)
def _get_graph() -> Neo4jGraph:
    return Neo4jGraph(
        url=os.getenv("GRAPH_URI"),
        username=os.getenv("GRAPH_USERNAME"),
        password=os.getenv("GRAPH_PASSWORD"),
    )


@lru_cache(maxsize=1)
def _get_llm() -> ChatOpenAI:
    return ChatOpenAI(
        model=os.getenv("OLLAMA_MODEL", "gemma4:26b"),
        base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1"),
        api_key=os.getenv("OPENAI_API_KEY", "ollama"),
        temperature=0,
    )


def _get_cypher_prompt() -> PromptTemplate:
    """Fetch versioned prompt from Langfuse when available; fall back locally."""
    langfuse = get_client()
    try:
        langfuse_prompt = langfuse.get_prompt(PROMPT_NAME, label=PROMPT_LABEL)
        return PromptTemplate.from_template(
            langfuse_prompt.get_langchain_prompt(),
            metadata={"langfuse_prompt": langfuse_prompt},
        )
    except Exception:
        return PromptTemplate.from_template(DEFAULT_CYPHER_TEMPLATE)


@observe(name="answer-graph-question", capture_input=False, capture_output=False)
def run_graph_qa_chain(question: str) -> str:
    """
    Answer a natural-language question against Neo4j with Langfuse tracing.

    Args:
        question: Natural language question about the graph.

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
            cypher_prompt=_get_cypher_prompt(),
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
    result = run_graph_qa_chain(example_question)
    print(f"Answer: {result}")
    get_client().flush()
