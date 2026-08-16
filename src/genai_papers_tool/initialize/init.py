import os
from functools import lru_cache
from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate
from langchain_neo4j import Neo4jGraph
from langchain_openai import ChatOpenAI
from langfuse import get_client


# Load credentials before any Langfuse client initialization.
load_dotenv(override=True)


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


def _get_cypher_prompt(prompt_name: str=PROMPT_NAME, label: str=PROMPT_LABEL, version: int|None=None) -> PromptTemplate:
    """Fetch versioned prompt from Langfuse when available; fall back locally."""
    langfuse = get_client()
    try:
        langfuse_prompt = langfuse.get_prompt(prompt_name, label, version=version)
        return PromptTemplate.from_template(
            langfuse_prompt.get_langchain_prompt(),
            metadata={"langfuse_prompt": langfuse_prompt},
        )
    except Exception:
        return PromptTemplate.from_template(DEFAULT_CYPHER_TEMPLATE)
