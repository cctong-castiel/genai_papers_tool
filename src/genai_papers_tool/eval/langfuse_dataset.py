import os
import json
import logging
from langfuse import create_dataset, create_dataset_item, get_dataset
import dotenv


logger = logging.getLogger(__name__)

# Load environment variables
dotenv.load_dotenv()

def create_langfuse_dataset(data_path: str,dataset_name: str, description: str, metadata: dict):
    """
    Create a dataset in Langfuse with the provided name, description, and metadata.

    :param data_path: Path to the JSON file containing the dataset.
    :param dataset_name: Name of the dataset to be created.
    :param description: Description of the dataset.
    :param metadata: Additional metadata for the dataset.
    :return: The created dataset object.
    """

    # load an array of questions and answers from a JSON file
    logger.info(f"Loading data from {data_path}")
    with open(data_path, 'r') as f:
        data = json.load(f)

    # create langfuse dataset
    logger.info(f"Creating dataset '{dataset_name}' with description '{description}' and metadata '{metadata}'")
    try:
        create_dataset(name=dataset_name)
    except Exception as e:
        logger.error(f"Error creating dataset: {e}")

    # add items to the dataset
    for item in data:
        try:
            create_dataset_item(
                dataset_name=dataset_name,
                input=item['question'],
                output=item['answer'],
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
        dataset = get_dataset(name=dataset_name)
        logger.info(f"Dataset '{dataset_name}' retrieved successfully.")
        return dataset
    except Exception as e:
        logger.error(f"Error retrieving dataset '{dataset_name}': {e}")
        return None
