from prefect import flow, task, get_run_logger
import time
import arxiv
import dotenv

from src.core.paper_processor.arxiv_processor import ArxivProcessor
from src.core.database.sqlite import PaperDatabase
from src.core.graph.graph_db import GraphDB
from src.initialize.load_env import ENV


dotenv.load_dotenv()

@task
def prepare_data(paper_type: str = "deep learning", limit: int = 5) -> str:
    # Get the Prefect logger for this task
    logger = get_run_logger()
    
    # Simulate data preparation work
    logger.info(f"Preparing data for paper type: {paper_type} with limit: {limit}...")
    time.sleep(2)  # Simulate time-consuming task
    
    table_name = ENV.TABLE_NAME
    graph_username = ENV.GRAPH_USERNAME
    graph_password = ENV.GRAPH_PASSWORD
    graph_uri = ENV.GRAPH_URI

    logger.debug(f"Using table: {table_name}, Graph URI: {graph_uri}")

    db_manager = PaperDatabase(table_name=table_name)
    graph_db_manager = GraphDB(uri=graph_uri, auth=(graph_username, graph_password))
    processor = ArxivProcessor(
        db_manager=db_manager,
        graph_db_manager=graph_db_manager
    )
    
    logger.info("Fetching papers from Arxiv...")
    search_results = processor.fetch_paper(paper_type, arxiv.SortCriterion.Relevance, limit=limit)
    
    logger.info(f"Fetched {len(search_results)} results. Generating metadata...")
    metadata = processor.generate_metadata(search_results)

    for index, paper in enumerate(metadata):
        logger.info(f"Processing Paper {index + 1}/{len(metadata)}:")
        logger.info(f"ID: {paper['paper_id']}")
        processor.db.get_paper_info()
        logger.debug(f"Full paper metadata: {paper}")

    logger.info("Data preparation complete.")
    return "prepared_data"

@flow(name="genai_paper_data_preparation_flow")
def data_preparation_flow(paper_type: str = "deep learning", limit: int = 5) -> None:
    # Get the Prefect logger for this flow
    logger = get_run_logger()
    
    logger.info(f"Starting data preparation flow for type: {paper_type}, limit: {limit}")
    
    # get the paper type from arguments
    prepared_data = prepare_data(paper_type=paper_type, limit=limit)
    logger.info(f"Flow completed with result: {prepared_data}")
    