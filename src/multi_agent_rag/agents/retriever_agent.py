"""RetrieverAgent: runs vector-store retrieval for each planned sub-query."""
from __future__ import annotations

from ..logging_config import get_logger
from ..retriever import RetrievedPassage, VectorStore
from .base import Agent

logger = get_logger(__name__)


class RetrieverAgent(Agent):
    """Executes retrieval against the vector store for each sub-query."""

    name = "retriever"

    def __init__(self, vector_store: VectorStore) -> None:
        self._vector_store = vector_store

    def run(self, sub_queries: list[str], top_k: int) -> dict[str, list[RetrievedPassage]]:
        """Retrieve passages for each sub-query.

        Returns a mapping of sub-query -> list of retrieved passages.
        """
        results: dict[str, list[RetrievedPassage]] = {}
        for sub_query in sub_queries:
            hits = self._vector_store.search(sub_query, top_k=top_k)
            results[sub_query] = hits
            logger.debug("Retrieved %d passages for sub-query: %s", len(hits), sub_query)
        return results
