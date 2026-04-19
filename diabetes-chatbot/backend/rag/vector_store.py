"""
ChromaDB vector store wrapper for diabetes literature.
"""
import logging
from typing import Optional

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)


class DiabetesVectorStore:
    """
    Persistent ChromaDB vector store backed by sentence-transformers embeddings.
    """

    def __init__(self, persist_path: str = "backend/data/chroma_db") -> None:
        self.client = chromadb.PersistentClient(
            path=persist_path,
            settings=Settings(anonymized_telemetry=False),
        )
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        self.collection = self.client.get_or_create_collection(
            name="diabetes_papers",
            metadata={"hnsw:space": "cosine"},
        )
        logger.info(
            "DiabetesVectorStore initialised — %d documents in collection",
            self.collection.count(),
        )

    # ------------------------------------------------------------------
    # Write helpers
    # ------------------------------------------------------------------

    def add_documents(self, documents: list[dict]) -> None:
        """
        Embed and persist a list of document dicts.

        Each dict must contain:
            id       – unique string identifier
            text     – the text to embed and store
            title    – paper title
            authors  – author string
            year     – publication year
            pmid     – PubMed identifier
        """
        if not documents:
            logger.warning("add_documents called with empty list — nothing to do.")
            return

        ids: list[str] = []
        texts: list[str] = []
        metadatas: list[dict] = []

        for doc in documents:
            doc_id = str(doc["id"])
            text = str(doc.get("text", "")).strip()
            if not text:
                continue
            ids.append(doc_id)
            texts.append(text)
            metadatas.append(
                {
                    "title": str(doc.get("title", "")),
                    "authors": str(doc.get("authors", "")),
                    "year": str(doc.get("year", "")),
                    "pmid": str(doc.get("pmid", "")),
                }
            )

        if not ids:
            logger.warning("All documents had empty text — nothing ingested.")
            return

        logger.info("Embedding %d document chunks …", len(ids))
        embeddings = self.model.encode(texts, show_progress_bar=True).tolist()

        # ChromaDB upsert in batches of 5 000 to avoid memory spikes
        batch_size = 5_000
        for start in range(0, len(ids), batch_size):
            end = start + batch_size
            self.collection.upsert(
                ids=ids[start:end],
                documents=texts[start:end],
                embeddings=embeddings[start:end],
                metadatas=metadatas[start:end],
            )
            logger.info("Upserted batch %d – %d", start, min(end, len(ids)))

        logger.info("Finished ingesting %d chunks.", len(ids))

    # ------------------------------------------------------------------
    # Read helpers
    # ------------------------------------------------------------------

    def search(self, query: str, top_k: int = 5) -> list[dict]:
        """
        Embed *query* and return the top-k most similar document chunks.

        Returns a list of dicts with keys:
            text, title, authors, year, pmid, distance
        """
        if self.collection.count() == 0:
            logger.warning("Vector store is empty — returning no results.")
            return []

        query_embedding = self.model.encode([query]).tolist()
        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=min(top_k, self.collection.count()),
            include=["documents", "metadatas", "distances"],
        )

        output: list[dict] = []
        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        for text, meta, dist in zip(documents, metadatas, distances):
            output.append(
                {
                    "text": text,
                    "title": meta.get("title", ""),
                    "authors": meta.get("authors", ""),
                    "year": meta.get("year", ""),
                    "pmid": meta.get("pmid", ""),
                    "distance": dist,
                }
            )

        return output

    def count(self) -> int:
        """Return the number of documents currently stored."""
        return self.collection.count()
