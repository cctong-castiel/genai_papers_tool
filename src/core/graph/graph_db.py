import logging

from src.core.graph.base import BaseGraph


logger = logging.getLogger(__name__)

class GraphDB(BaseGraph):
    def __init__(self, uri: str, auth: tuple = None):
        self.uri = uri
        self.auth = auth

    def build_graph(self, data: list) -> None:
        logger.info(f"Building graph with data: {data}")
        # Implement graph building logic here
        pass

    def query_graph(self, query: str) -> list:
        logger.info(f"Querying graph with query: {query}")
        # Implement graph querying logic here
        return []