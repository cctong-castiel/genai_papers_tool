import os
import json
import logging
import argparse
from langfuse import get_client, observe, propagate_attributes, Langfuse
from datetime import datetime, timezone, timedelta

from genai_papers_tool.core.llm.llm_processor import OpenAIProcessor
from genai_papers_tool.utils.utils import _cosine_similarity_cypher
from genai_papers_tool.eval.schemas.schema import GraphQueryResponse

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

@observe(name="paper-graphrag-prompt-experiment", capture_input=False, capture_output=False)
def run_prompt_experiment(dataset_name: str, prompt_name: str, prompt_version: int):
    """
    Run a prompt experiment using Langfuse.

    :param dataset_name: Name of the dataset to use for the experiment.
    :param prompt_name: Name of the prompt to use for the experiment.
    :param prompt_version: Version of the prompt to use for the experiment.
    """
    # Fetch the dataset and prompt from Langfuse
    dataset = langfuse_client.get_dataset(name=dataset_name)
    
    # Create a unique run name to group these experiment results together
    tz_utc_plus_8 = timezone(timedelta(hours=8))
    run_name = f"{dataset_name}_{prompt_name}_v{prompt_version}_{datetime.now(tz=tz_utc_plus_8).strftime('%Y-%m-%d_%H-%M-%S')}"

    # Set attributes for the current observation
    with propagate_attributes(
        session_id=f"prompt_experiment_{run_name}",
        tags=["prompt-experiment"],
        metadata={"dataset": dataset_name, "prompt": prompt_name, "version": prompt_version},
    ):
        # Iterate through each item in the dataset and run the prompt
        for index, item in enumerate(dataset.items):

            logger.info(f"Running prompt for dataset item {item.id} (Index: {index}). Input: {item.input}")

            # Fetch the prompt from Langfuse
            prompt_object = langfuse_client.get_prompt(name=prompt_name, version=prompt_version)
            langfuse_prompt = prompt_object.compile(question=item.input)
            
            # Run the prompt with the input from the dataset item
            completion = openai_client.chat_completion(prompts=langfuse_prompt, response_format=GraphQueryResponse)

            output_text = completion.choices[0].message.content
            output_obj = json.loads(output_text) if output_text else {"query": ""}
            output_text = output_obj.get("query", "")
            logger.info(f"Output for dataset item {item.id} (Index: {index}): {output_text}")

            # # extract only the cypher query part
            # output_text = _extract_cypher_query(output_text)

            # Update the current observation with the output and any relevant metadata
            logger.info(f"Updating trace for dataset item {item.id} (Index: {index}) with output and metadata.")
            langfuse_client.update_current_generation(
                input=item.input,
                output=output_text,
                metadata={"model": model_name, "prompt_version": prompt_version},
            )

            # Run evaluations
            expected_output = item.expected_output
            logger.info(f"Evaluating output for dataset item {item.id} (Index: {index}). Expected: {expected_output}, Got: {output_text}")

            # Simple evaluation: check if the output matches the expected output
            logger.info(f"output_text: {output_text}\n")
            logger.info(f"expected_output: {expected_output}\n")
            similarity = _cosine_similarity_cypher(output_text, expected_output)
            is_correct = similarity > 0.8  # You can adjust the threshold as needed
            logger.info(f"is_correct for dataset item {item.id} (Index: {index}): {is_correct} with similarity score: {similarity}")

            # Log the evaluation result
            logger.info(f"Scoring dataset item {item.id} (Index: {index}) with evaluation result.")
            langfuse_client.create_score(
                name="cypher_query_corretness",
                value=is_correct,
                comment=f"Expected: {expected_output}, Got: {output_text}",
                trace_id=langfuse_client.get_current_trace_id(),
                observation_id=langfuse_client.get_current_observation_id()
            )

    # Flush SDK buffer to guarantee all traces are sent to Langfuse
    logger.info(f"Flushing Langfuse traces for prompt experiment '{run_name}'.")
    langfuse_client.flush()
    logger.info(f"Prompt experiment '{run_name}' completed and flushed to Langfuse.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run a prompt experiment using Langfuse.")
    parser.add_argument("--dataset_name", type=str, required=True, help="Name of the dataset to use for the experiment.", default="arxiv_dataset")
    parser.add_argument("--prompt_name", type=str, required=True, help="Name of the prompt to use for the experiment.", default="graph_qa_prompt")
    parser.add_argument("--prompt_version", type=int, required=True, help="Version of the prompt to use for the experiment.", default=2)

    args = parser.parse_args()

    run_prompt_experiment(args.dataset_name, args.prompt_name, args.prompt_version)