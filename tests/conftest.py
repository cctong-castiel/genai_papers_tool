import os


# Set default dummy environment variables for module-level initializations
os.environ.setdefault("OPENAI_API_KEY", "mock-openai-key")
os.environ.setdefault("GRAPH_URI", "mock-graph-uri")
os.environ.setdefault("GRAPH_USERNAME", "mock-username")
os.environ.setdefault("GRAPH_PASSWORD", "mock-password")
os.environ.setdefault("TABLE_NAME", "test_mock_papers_index")