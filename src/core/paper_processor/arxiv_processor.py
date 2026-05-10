import arxiv

from src.core.paper_processor.base import BasePaperProcessor


class ArxivProcessor(BasePaperProcessor):
    def __init__(self, page_size: int = 10, delay: int = 3, retries: int = 3):
        self.client = arxiv.Client(
            page_size=page_size,
            delay_seconds=delay,
            num_retries=retries
        )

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
        for result in search.results():
            metadata = {
                "title": result.title,
                "authors": [author.name for author in result.authors],
                "published": result.published,
                "summary": result.summary,
                "pdf_url": result.pdf_url
            }
            metadata_list.append(metadata)
        return metadata_list
    

if __name__ == "__main__":
    processor = ArxivProcessor()
    search_results = processor.fetch_paper("deep learning", arxiv.SortCriterion.Relevance, limit=5)
    metadata = processor.generate_metadata(search_results)
    for paper in metadata:
        print(paper)