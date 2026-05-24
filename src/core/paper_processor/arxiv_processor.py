from datetime import datetime
import arxiv
import logging

from src.core.paper_processor.base import BasePaperProcessor
from src.core.database.sqlite import PaperDatabase


logger = logging.getLogger(__name__)

class ArxivProcessor(BasePaperProcessor):
    def __init__(self, 
                 db_manager,
                 page_size: int = 10, 
                 delay: int = 3, 
                 retries: int = 3):
        self.client = arxiv.Client(
            page_size=page_size,
            delay_seconds=delay,
            num_retries=retries
        )
        self.db = db_manager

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
    
    def generate_metadata(self, search: arxiv.Search) -> list:
        """
        Generate metadata for each paper in the search results.
        
        :param search (arxiv.Search): The search results object.
        
        :return (list): A list of dictionaries containing paper metadata.
        """
        metadata_list = []
        for result in self.client.results(search):

            print(f"result: {vars(result)}\n")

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
            self.db.add_paper(
                paper_id=metadata["paper_id"],
                title=metadata["title"],
                authors=", ".join(metadata["authors"]),
                updated=metadata["updated_timestamp"].isoformat(),
                published=metadata["published_timestamp"].isoformat(),
                summary=metadata["summary"],
                comment=metadata["comment"],
                primary_category=metadata["primary_category"],
                pdf_url=metadata["pdf_url"],
                date=metadata["download_date"]
            )

            # Append the metadata to the list
            metadata_list.append(metadata)
        return metadata_list
    

if __name__ == "__main__":
    db_manager = PaperDatabase(table_name="test_papers_index")
    processor = ArxivProcessor(db_manager=db_manager)
    search_results = processor.fetch_paper("deep learning", arxiv.SortCriterion.Relevance, limit=5)
    metadata = processor.generate_metadata(search_results)
    for index, paper in enumerate(metadata):
        print(f"Paper {index + 1}:")
        print(f"ID: {paper['paper_id']}")
        processor.db.get_paper_info()
        print(paper)