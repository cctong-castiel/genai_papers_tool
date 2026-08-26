import json
import logging
import argparse
import os
from langfuse import Langfuse 
import dotenv

from genai_papers_tool.utils.utils import get_item_id

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

logger = logging.getLogger(__name__)


# Load environment variables
dotenv.load_dotenv()

langfuse = Langfuse()

def create_langfuse_dataset(data_path: str, dataset_name: str, metadata: dict):
    """
    Create a dataset in Langfuse with the provided name, description, and metadata.

    :param data_path: Path to the JSON file containing the dataset.
    :param dataset_name: Name of the dataset to be created.
    :param metadata: Additional metadata for the dataset.
    :return: The created dataset object.
    """

    # load an array of questions and answers from a JSON file
    logger.info(f"Loading data from {data_path}")
    with open(data_path, 'r') as f:
        data = json.load(f)

    # create langfuse dataset
    logger.info(f"Creating dataset '{dataset_name}' with metadata '{metadata}'")
    try:
        langfuse.create_dataset(name=dataset_name)
    except Exception as e:
        logger.error(f"Error creating dataset: {e}")

    # add items to the dataset
    for item in data:
        try:
            item_id = get_item_id(dataset_name, item['question'])

            answer = item.get('answer', None)

            langfuse.create_dataset_item(
                id=item_id,
                dataset_name=dataset_name,
                input=item['question'],
                expected_output=answer,
                metadata=metadata
            )
        except Exception as e:
            logger.error(f"Error adding item to dataset: {e}")

    logger.info(f"Dataset '{dataset_name}' created successfully with {len(data)} items.")


def get_langfuse_dataset(dataset_name: str):
    """
    Retrieve a dataset from Langfuse by its name.

    :param dataset_name: Name of the dataset to retrieve.
    :return: The retrieved dataset object.
    """
    try:
        dataset = langfuse.get_dataset(name=dataset_name)
        logger.info(f"Dataset '{dataset_name}' retrieved successfully.")
        return dataset
    except Exception as e:
        logger.error(f"Error retrieving dataset '{dataset_name}': {e}")
        return None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run a prompt experiment using Langfuse.")
    parser.add_argument("--filename", type=str, required=True, help="Name of the JSON file containing the dataset (without .json extension).")
    parser.add_argument("--dataset_name", type=str, required=True, help="Name of the dataset to use for the experiment.", default="arxiv_dataset")
    parser.add_argument("--source", type=str, required=False, help="Name of the source.", default="arxiv")
    parser.add_argument("--type", type=str, required=False, help="Type of the dataset source.", default="academic_papers")

    args = parser.parse_args()

    # Example usage
    filename = os.path.basename(args.filename)
    data_path = os.path.abspath(os.path.join("/Users/tongcc/dev/projects/genai_papers_tool/data", f"{filename}.json"))

    # Ensure the resolved path is within the intended directory
    base_dir = "/Users/tongcc/dev/projects/genai_papers_tool/data"
    if not data_path.startswith(os.path.abspath(base_dir)):
        raise ValueError("Access denied: Path traversal attempt detected.")

    dataset_name = args.dataset_name
    metadata = {"source": args.source, "type": args.type}

    create_langfuse_dataset(data_path, dataset_name, metadata)
