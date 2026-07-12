from datetime import datetime
import arxiv
import logging

from genai_papers_tool.core.database.sqlite import PaperDatabase
from genai_papers_tool.core.graph.graph_db import GraphDB


logger = logging.getLogger(__name__)

class ArxivProcessor:
    def __init__(self, 
                 db_manager: PaperDatabase,
                 graph_db_manager: GraphDB,
                 page_size: int = 10, 
                 delay: int = 3, 
                 retries: int = 3):
        self.client = arxiv.Client(
            page_size=page_size,
            delay_seconds=delay,
            num_retries=retries
        )
        self.db = db_manager
        self.graph_db = graph_db_manager

    def fetch_paper(self, query: str, sort_by: arxiv.SortCriterion, limit: int = 50) -> arxiv.Search:
        """
        Fetch papers from arXiv based on the query, sorting criterion, and limit.
        
        :param query (str): The search query string.
        :param sort_by (arxiv.SortCriterion): The sorting criterion (e.g., relevance, lastUpdatedDate, submittedDate).
        :param limit (int): The maximum number of results to fetch.
        
        :return (arxiv.Search): An arxiv.Search object containing the search results.
        """
        
        # Fetch the paper using arxiv library
        search = arxiv.Search(
            query=query,
            sort_by=sort_by,
            max_results=limit
        )
        return search
    
    def save_to_db(self, metadata: dict) -> None:
        """
        Save the paper metadata to the database.

        :param metadata (dict): A dictionary containing paper metadata.
        """
        print("Saving metadata to database")
        # Save the metadata to the database
        self.db.add_paper(
            paper_id=metadata["paper_id"],
            title=metadata["title"],
            authors=", ".join(metadata["authors"]),
            updated_timestamp=metadata["updated_timestamp"].isoformat(),
            published_timestamp=metadata["published_timestamp"].isoformat(),
            summary=metadata["summary"],
            comment=metadata["comment"],
            primary_category=metadata["primary_category"],
            pdf_url=metadata["pdf_url"],
            date=metadata["download_date"]
        )
        print("Metadata saved to database")

    def save_to_graph_db(self, metadata: dict) -> None:
        """
        Save the paper metadata to the graph database.

        :param metadata (dict): A dictionary containing paper metadata.
        """
        print("Saving metadata to graph database")
        # Implement logic to save metadata to graph database

        # get the author and paper information in the metadata
        authors = metadata["authors"]
        paper_id = metadata["paper_id"]
        title = metadata["title"]

        # Create a node for the paper
        self.graph_db.create_node(
            label="Paper",
            properties={
                "paper_id": paper_id,
                "title": title,
                "updated_timestamp": metadata["updated_timestamp"].isoformat(),
                "published_timestamp": metadata["published_timestamp"].isoformat(),
                "summary": metadata["summary"],
                "comment": metadata["comment"],
                "primary_category": metadata["primary_category"],
                "pdf_url": metadata["pdf_url"],
            }
        )
        paper_node_id = self.graph_db.get_node_id(label="Paper", property_key="title", property_value=title)

        # Create a node for each author and create a relationship between the author and the paper
        for author in authors:
            self.graph_db.create_node(label="Author", properties={"name": author})
            author_node_id = self.graph_db.get_node_id(label="Author", property_key="name", property_value=author)
            self.graph_db.create_relationship(
                from_node_id=author_node_id, to_node_id=paper_node_id, relationship_type="AUTHORED"
            )
        print("Metadata saved to graph database")

    def generate_metadata(self, search: arxiv.Search) -> list:
        """
        Generate metadata for each paper in the search results.
        
        :param search (arxiv.Search): The search results object.
        
        :return (list): A list of dictionaries containing paper metadata.
        """
        metadata_list = []
        search_results = list(self.client.results(search))
        print(f"Fetched {len(search_results)} results. Generating metadata...")
        for index, result in enumerate(search_results):

            print(f"result {index}\n")

            # check if the paper is already downloaded
            if self.db.is_paper_downloaded(paper_id=result.entry_id):
                logger.info(f"Paper with ID {result.entry_id} is already downloaded. Skipping metadata generation.")
                continue

            metadata = {
                "paper_id": result.entry_id,
                "title": result.title,
                "authors": [author.name for author in result.authors],
                "updated_timestamp": result.updated,
                "published_timestamp": result.published,
                "summary": result.summary,
                "comment": result.comment,
                "primary_category": result.primary_category,
                "pdf_url": result.pdf_url,
                "download_date": datetime.now()
            }

            # Save the metadata to the database
            self.save_to_db(metadata)

            # Save the metadata to the graph database
            self.save_to_graph_db(metadata)

            # Append the metadata to the list
            metadata_list.append(metadata)
            print(f"Metadata for paper {index + 1} generated and saved.")
        return metadata_list
    

if __name__ == "__main__":
    import os
    import dotenv

    dotenv.load_dotenv()
    graph_username = os.getenv("GRAPH_USERNAME")
    graph_password = os.getenv("GRAPH_PASSWORD")

    db_manager = PaperDatabase(table_name="test_papers_index")
    graph_db_manager = GraphDB(uri="neo4j://127.0.0.1:7687", auth=(graph_username, graph_password))
    processor = ArxivProcessor(
        db_manager=db_manager,
        graph_db_manager=graph_db_manager
    )
    search_results = processor.fetch_paper("deep learning", arxiv.SortCriterion.Relevance, limit=5)
    metadata = processor.generate_metadata(search_results)
    for index, paper in enumerate(metadata):
        print(f"Paper {index + 1}:")
        print(f"ID: {paper['paper_id']}")
        processor.db.get_paper_info()
        print(paper)