import hashlib
import re
from collections import Counter
from math import sqrt


def _extract_cypher_query(text: str) -> str:
    """Extract the Cypher query from a model response using regex."""
    if not text:
        return ""

    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:cypher)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"^(?:cypher|query)\s*:\s*", "", cleaned, flags=re.IGNORECASE)

    match = re.search(r"(?is)(MATCH|OPTIONAL\s+MATCH|CREATE|MERGE|WITH|RETURN)\b.*", cleaned)
    if match:
        return match.group(0).strip()
    return cleaned


def _normalize_cypher_query(query: str) -> str:
    """Normalize a Cypher query for token-based similarity comparison."""
    if not query:
        return ""

    normalized = query.strip().lower()
    normalized = re.sub(r"\s+", " ", normalized)
    normalized = re.sub(r"[^a-z0-9\s]", " ", normalized)
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return normalized


def _cosine_similarity_cypher(query_a: str, query_b: str) -> float:
    """Return a cosine similarity score between two Cypher queries."""
    a = _normalize_cypher_query(query_a)
    b = _normalize_cypher_query(query_b)

    if not a or not b:
        return 0.0

    tokens_a = Counter(a.split())
    tokens_b = Counter(b.split())
    all_tokens = set(tokens_a) | set(tokens_b)

    dot_product = sum(tokens_a[token] * tokens_b[token] for token in all_tokens)
    magnitude_a = sqrt(sum(value * value for value in tokens_a.values()))
    magnitude_b = sqrt(sum(value * value for value in tokens_b.values()))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)


def get_item_id(dataset_name: str, question: str) -> str:
    """Generate a unique item ID based on the dataset name and question."""
    unique_string = f"{dataset_name}:{question}"
    return hashlib.sha256(unique_string.encode("utf-8")).hexdigest()
