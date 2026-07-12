import logging

from genai_papers_tool.core.graph.base import BaseGraph


logger = logging.getLogger(__name__)


class GraphDB(BaseGraph):
    def __init__(self, uri: str, auth: tuple = None):
        super().__init__(uri, auth)

    def enforce_uniqueness(self, label: str, property_key: str) -> None:
        logger.info(
            f"Enforcing uniqueness on label: {label} and property: {property_key}"
        )
        with self.driver.session() as session:
            query = (
                f"CREATE CONSTRAINT {label}_unique IF NOT EXISTS "
                f"FOR (n:{label}) REQUIRE n.{property_key} IS UNIQUE"
            )
            session.run(query)

    def get_node_id(self, label: str, property_key: str, property_value: str) -> str:
        logger.info(
            f"Getting node ID for label: {label}, property: {property_key}, value: {property_value}"
        )
        with self.driver.session() as session:
            query = (
                f"MATCH (n:{label} {{{property_key}: $property_value}}) "
                f"RETURN elementId(n) AS node_id"
            )
            result = session.run(query, property_value=property_value)
            record = result.single()
            return record["node_id"] if record else None

    def create_node(self, label: str, properties: dict) -> None:
        logger.info(f"Creating node with label: {label} and properties: {properties}")
        # Implement node creation logic here
        with self.driver.session() as session:
            # convert properties dict to string format for Cypher query
            props = ", ".join([f"{key}: ${key}" for key in properties.keys()])
            query = f"MERGE (n:{label} {{ {props} }}) RETURN n"
            session.run(query, **properties)

    def create_relationship(
        self, from_node_id: str, to_node_id: str, relationship_type: str
    ) -> None:
        logger.info(
            f"Creating relationship from {from_node_id} to {to_node_id} with type: {relationship_type}"
        )
        # Implement relationship creation logic here
        with self.driver.session() as session:
            query = f"""
                MATCH (a), (b)
                WHERE elementId(a) = $from_node_id AND elementId(b) = $to_node_id
                MERGE (a)-[r:{relationship_type}]->(b)
                RETURN r
            """
            session.run(query, from_node_id=from_node_id, to_node_id=to_node_id)

    def build_graph(self, cypher_query: str) -> None:
        logger.info(f"Building graph with query: {cypher_query}")
        # Implement graph building logic here
        with self.driver.session() as session:
            session.run(cypher_query)

    def query_graph(self, cypher_query: str) -> list:
        logger.info(f"Querying graph with query: {cypher_query}")
        # Implement graph querying logic here
        with self.driver.session() as session:
            result = session.run(cypher_query)
            return [record for record in result]


if __name__ == "__main__":
    import os
    import dotenv

    dotenv.load_dotenv()
    graph_username = os.getenv("GRAPH_USERNAME")
    graph_password = os.getenv("GRAPH_PASSWORD")

    # Example usage
    graph_db = GraphDB(
        uri="neo4j://127.0.0.1:7687", auth=(graph_username, graph_password)
    )
    graph_db.enforce_uniqueness(label="Paper", property_key="paper_id")
    graph_db.enforce_uniqueness(label="Author", property_key="name")
    graph_db.create_node(
        label="Paper",
        properties={
            "citations": 3,
            "title": "Graph Databases 101",
            "year": "2020",
        },
    )
    paper_node_id = graph_db.get_node_id(
        label="Paper", property_key="title", property_value="Graph Databases 101"
    )
    graph_db.create_node(
        label="Author", properties={"name": "John Doe", "field": "Computer Science"}
    )
    author_node_id = graph_db.get_node_id(
        label="Author", property_key="name", property_value="John Doe"
    )
    graph_db.create_relationship(
        from_node_id=author_node_id,
        to_node_id=paper_node_id,
        relationship_type="AUTHORED",
    )
    results = graph_db.query_graph(
        "MATCH (a:Author)-[:AUTHORED]->(p:Paper) RETURN p.title, a.name"
    )
    print(results)
