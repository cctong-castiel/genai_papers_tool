from prefect import flow, task
import time
import os
import arxiv
import dotenv
import logging

from src.core.paper_processor.arxiv_processor import ArxivProcessor
from src.core.database.sqlite import PaperDatabase
from src.core.graph.graph_db import GraphDB
from src.core.initialize.load_env import ENV


dotenv.load_dotenv()

logger = logging.getLogger(__name__)

@task
def prepare_data(paper_type: str = "deep learning", limit: int = 5) -> str:
    # Simulate data preparation work
    logger.info("Preparing data...")
    time.sleep(2)  # Simulate time-consuming task
    
    table_name = ENV.TABLE_NAME
    graph_username = ENV.GRAPH_USERNAME
    graph_password = ENV.GRAPH_PASSWORD
    graph_uri = ENV.GRAPH_URI

    db_manager = PaperDatabase(table_name=table_name)
    graph_db_manager = GraphDB(uri=graph_uri, auth=(graph_username, graph_password))
    processor = ArxivProcessor(
        db_manager=db_manager,
        graph_db_manager=graph_db_manager
    )
    search_results = processor.fetch_paper(paper_type, arxiv.SortCriterion.Relevance, limit=limit)
    metadata = processor.generate_metadata(search_results)

    for index, paper in enumerate(metadata):
        logger.info(f"Paper {index + 1}:")
        logger.info(f"ID: {paper['paper_id']}")
        processor.db.get_paper_info()
        logger.info(paper)

    logger.info("Data preparation complete.")
    return "prepared_data"

@flow(name="genai_paper_data_preparation_flow")
def data_preparation_flow(paper_type: str = "deep learning", limit: int = 5) -> None:
    # get the paper type from arguments
    prepared_data = prepare_data(paper_type=paper_type, limit=limit)
    logger.info(f"Flow completed with result: {prepared_data}")
    