import os
import arxiv
import dotenv
import json
import sys

# Import core components
# Since this script will be run in a container or a specific environment, 
# we ensure the src directory is in the python path.
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from genai_papers_tool.core.paper_processor.arxiv_processor import ArxivProcessor
from genai_papers_tool.core.database.sqlite import PaperDatabase
from genai_papers_tool.core.graph.graph_db import GraphDB
from genai_papers_tool.initialize.load_env import ENV

# Load environment variables
dotenv.load_dotenv()

def prepare_data(paper_type: str = "deep learning", limit: int = 5):
    """
    Adapted data preparation logic for n8n workflow.
    Instead of Prefect flows, this function returns a JSON-serializable 
    result that n8n can process.
    """
    print(f"Preparing data for paper type: {paper_type} with limit: {limit}...")
    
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
    
    print("Fetching papers from Arxiv...")
    search_results = processor.fetch_paper(paper_type, arxiv.SortCriterion.Relevance, limit=limit)
    
    # Note: generate_metadata is assumed to be in ArxivProcessor based on original file
    # If it's missing in the provided snippet, it should be implemented there.
    try:
        metadata = processor.generate_metadata(search_results)
    except AttributeError:
        # Fallback if generate_metadata is not yet implemented in the provided snippet
        # This is a simplified version of what generate_metadata likely does
        metadata = []
        for result in search_results:
            metadata.append({
                "paper_id": result.entry_id,
                "title": result.title,
                "authors": [author.name for author in result.authors],
                "summary": result.summary,
                "pdf_url": result.pdf_url,
                "published": result.published.isoformat()
            })

    processed_papers = []
    for index, paper in enumerate(metadata):
        print(f"Processing Paper {index + 1}/{len(metadata)}: {paper.get('paper_id')}")
        processed_papers.append(paper)

    print("Data preparation complete.")
    return processed_papers

if __name__ == "__main__":
    # n8n can pass arguments via command line or environment variables
    # Here we use command line arguments for flexibility
    p_type = sys.argv[1] if len(sys.argv) > 1 else "deep learning"
    p_limit = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    
    results = prepare_data(paper_type=p_type, limit=p_limit)
    
    # Output as JSON so n8n can easily parse the result
    # Use a custom default handler to convert datetime objects to ISO strings
    print(json.dumps(results, default=lambda o: o.isoformat() if hasattr(o, 'isoformat') else str(o)))
