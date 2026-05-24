from abc import ABC, abstractmethod
import neo4j
from neo4j import GraphDatabase


class BaseGraph(ABC):
    def __init__(self, uri: str, auth: tuple = None):
        self.uri = uri
        self.auth = auth
        self.driver = GraphDatabase.driver(uri, auth=auth) if auth else GraphDatabase.driver(uri)

    @abstractmethod
    def enforce_uniqueness(self, label: str, property_key: str) -> None
        pass

    @abstractmethod
    def get_node_id(self, label: str, property_key: str, property_value: str) -> str:
        pass

    @abstractmethod
    def create_node(self, label: str, properties: dict) -> None:
        pass

    @abstractmethod
    def create_relationship(self, from_node_id: str, to_node_id: str, relationship_type: str) -> None:
        pass

    @abstractmethod
    def build_graph(self, data: list) -> None:
        pass

    @abstractmethod
    def query_graph(self, query: str) -> list:
        pass