"""
High-level retriever used by agents to query the diabetes vector store.
"""
import logging

from backend.rag.vector_store import DiabetesVectorStore

logger = logging.getLogger(__name__)


class DiabetesRetriever:
    """
    Thin facade over :class:`DiabetesVectorStore` that agents interact with.
    """

    def __init__(self, persist_path: str = "backend/data/chroma_db") -> None:
        self.store = DiabetesVectorStore(persist_path=persist_path)

    def search(self, query: str, top_k: int = 5) -> list[dict]:
        """
        Search the vector store and return the top-k relevant chunks.

        Each returned dict contains: text, title, authors, year, pmid, distance.
        """
        results = self.store.search(query, top_k=top_k)
        logger.debug("Retriever returned %d results for query: %r", len(results), query)
        return results

    def is_populated(self) -> bool:
        """Return True when the vector store contains at least one document."""
        return self.store.count() > 0
