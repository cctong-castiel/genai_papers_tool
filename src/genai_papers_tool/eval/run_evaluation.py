import os
import logging
from langfuse import Langfuse
from datetime import datetime, timezone, timedelta

from genai_papers_tool.core.llm.llm_processor import OpenAIProcessor


logger = logging.getLogger(__name__)

# Initialize clients
langfuse = Langfuse()

openai_api_key = os.getenv("OPENAI_API_KEY", "ollama")
base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
model_name = os.getenv("OLLAMA_MODEL", "gemma4:26b")
openai_client = OpenAIProcessor(
    base_url=base_url, model_name=model_name, api_key=openai_api_key
)

def run_prompt_experiment(dataset_name: str, prompt_name: str, prompt_version: int):
    """
    Run a prompt experiment using Langfuse.

    :param dataset_name: Name of the dataset to use for the experiment.
    :param prompt_name: Name of the prompt to use for the experiment.
    :param prompt_version: Version of the prompt to use for the experiment.
    """
    # Fetch the dataset and prompt from Langfuse
    dataset = langfuse.get_dataset(name=dataset_name)
    langfuse_prompt = langfuse.get_prompt(name=prompt_name, version=prompt_version)

    # Create a unique run name to group these experiment results together
    tz_utc_plus_8 = timezone(timedelta(hours=8))
    run_name = f"{dataset_name}_{prompt_name}_v{prompt_version}_{datetime.now(tz=tz_utc_plus_8).strftime('%Y-%m-%d_%H-%M-%S')}"

    # Iterate through each item in the dataset and run the prompt
    for item in dataset.items:

        # Create langfuse trace to dataset item
        with langfuse.trace(
            name="paper-graphrag-prompt-experiment",
            run_name=run_name,
            dataset_item_id=item.id,
            tags=["prompt-experiment"],
            metadata={"dataset": dataset_name, "prompt": prompt_name, "version": prompt_version},
        ) as trace:
            
            # Run the prompt with the input from the dataset item
            completion = openai_client.chat_completion(prompts=langfuse_prompt)

            output_text = completion.choices[0].message.content

            # Update the trace with the output and any relevant metadata
            trace.update_output(
                input=item.input,
                output=output_text,
                metadata={"model": model_name, "prompt_version": prompt_version},
            )

            # Run evaluations
            expected_output = item.expected_output.get("correct_answer", "")

            # Simple evaluation: check if the output matches the expected output
            is_correct = output_text.lower().strip() == expected_output.lower().strip()

            # Log the evaluation result
            trace.score(
                name="cypher_query_corretness",
                value=is_correct,
                comment=f"Expected: {expected_output}, Got: {output_text}"
            )

    # Flush SDK buffer to guarantee all traces are sent to Langfuse
    langfuse.flush()
    logger.info(f"Prompt experiment '{run_name}' completed and flushed to Langfuse.")
