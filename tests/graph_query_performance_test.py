import os
import logging
import argparse
from langfuse import get_client, observe, propagate_attributes, Langfuse
from langfuse.langchain import CallbackHandler
from langchain_neo4j import GraphCypherQAChain
from datetime import datetime, timezone, timedelta

from genai_papers_tool.core.llm.llm_processor import OpenAIProcessor
from genai_papers_tool.initialize.init import _get_cypher_prompt, _get_graph, _get_llm

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

logger = logging.getLogger(__name__)


# Initialize clients
langfuse_client = get_client()
langfuse_obj = Langfuse()

openai_api_key = os.getenv("OPENAI_API_KEY", "ollama")
base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
model_name = os.getenv("OLLAMA_MODEL", "gemma4:26b")
openai_client = OpenAIProcessor(
    base_url=base_url, model_name=model_name, api_key=openai_api_key
)

@observe(name="graph-query-performance-test", capture_input=False, capture_output=False)
def run_query_performance_test(dataset_name: str, prompt_name: str, prompt_version: int):
    """
    Run a performance test for graph queries using Langfuse.

    This function fetches a dataset of graph queries from Langfuse and executes each query using the OpenAIProcessor.
    It measures the performance of each query execution and logs the results.

    :param dataset_name: Name of the dataset to use for the performance test.
    :param prompt_name: Name of the prompt to use for the performance test.
    :param prompt_version: Version of the prompt to use for the performance test.

    :return: None
    """

    # initialize the Langfuse client
    langfuse_handler = CallbackHandler()

    # Fetch the dataset from Langfuse
    dataset = langfuse_client.get_dataset(name=dataset_name)
    
    # Create a unique run name to group these experiment results together
    tz_utc_plus_8 = timezone(timedelta(hours=8))
    run_name = f"{dataset_name}_performance_test_{datetime.now(tz=tz_utc_plus_8).strftime('%Y-%m-%d_%H-%M-%S')}"

    # Set attributes for the current observation
    with propagate_attributes(
        session_id=f"query_performance_test_{run_name}",
        tags=["query-performance-test"],
        metadata={"dataset": dataset_name},
    ):
        # Iterate through each item in the dataset and run the query
        for index, item in enumerate(dataset.items):
            logger.info(f"Running query for dataset item {item.id} (Index: {index}). Input: {item.input}")

            # langfuse chain
            chain = GraphCypherQAChain.from_llm(
                cypher_llm=_get_llm(),
                qa_llm=_get_llm(),
                graph=_get_graph(),
                cypher_prompt=_get_cypher_prompt(prompt_name=prompt_name, version=prompt_version),
                verbose=True,
                return_intermediate_steps=True,
                allow_dangerous_requests=True,
            )
            
            # Run the query with the input from the dataset item
            response = chain.invoke(
                {"query": item.input},
                config={
                    "callbacks": [langfuse_handler],
                    "run_name": "graph-query-test",
                    "metadata": {"langfuse_tags": ["graph-query-performance-test"]},
                },
            )
            logger.info(f"Query execution completed for item {item.id}. Response: {response}")

            # Log the result of the query execution
            answer = response["result"] if isinstance(response, dict) else str(response)
            logger.info(f"Query result for item {item.id}: {answer if answer else 'No answer returned'}")

    # Flush SDK buffer to guarantee all traces are sent to Langfuse
    logger.info(f"Flushing Langfuse traces for prompt experiment '{run_name}'.")
    langfuse_client.flush()
    logger.info(f"Prompt experiment '{run_name}' completed and flushed to Langfuse.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run a prompt experiment using Langfuse.")
    parser.add_argument("--prompt_name", type=str, required=True, help="Name of the prompt to use for the experiment.", default="graph_qa_prompt")
    parser.add_argument("--prompt_version", type=int, required=True, help="Version of the prompt to use for the experiment.", default=2)
    parser.add_argument("--dataset_name", type=str, required=False, help="Name of the dataset to use for the experiment.", default="arxiv_test")

    args = parser.parse_args()

    run_query_performance_test(dataset_name=args.dataset_name, prompt_name=args.prompt_name, prompt_version=args.prompt_version)