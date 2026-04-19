"""
Ingestion pipeline — reads raw diabetes papers JSON and loads chunks into ChromaDB.

Usage:
    python -m backend.data.ingest_pipeline
    # or directly:
    python backend/data/ingest_pipeline.py
"""
import json
import logging
from pathlib import Path

from backend.rag.vector_store import DiabetesVectorStore

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)

DEFAULT_PAPERS_PATH = "backend/data/raw/diabetes_papers.json"


# ---------------------------------------------------------------------------
# Text chunking
# ---------------------------------------------------------------------------


def chunk_text(text: str, chunk_size: int = 512, overlap: int = 64) -> list[str]:
    """
    Split *text* into overlapping word-based chunks.

    Args:
        text:       The full text to chunk.
        chunk_size: Target number of words per chunk.
        overlap:    Number of words shared between consecutive chunks.

    Returns:
        List of text chunks (strings).  Returns an empty list for blank input.
    """
    text = text.strip()
    if not text:
        return []

    words = text.split()
    if len(words) <= chunk_size:
        return [" ".join(words)]

    chunks: list[str] = []
    step = max(1, chunk_size - overlap)
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        if end == len(words):
            break
        start += step

    return chunks


# ---------------------------------------------------------------------------
# Ingestion
# ---------------------------------------------------------------------------


def ingest_papers(papers_path: str = DEFAULT_PAPERS_PATH) -> int:
    """
    Read raw papers JSON, chunk each abstract + body, and upsert into ChromaDB.

    Returns:
        Total number of chunks ingested.
    """
    path = Path(papers_path)
    if not path.exists():
        raise FileNotFoundError(
            f"Papers file not found: {path}\n"
            "Run backend/data/fetch_pubmed.py first to download papers."
        )

    logger.info("Loading papers from %s …", path)
    papers: list[dict] = json.loads(path.read_text(encoding="utf-8"))
    logger.info("Loaded %d papers.", len(papers))

    if not papers:
        logger.warning("No papers found in %s — nothing to ingest.", path)
        return 0

    store = DiabetesVectorStore()
    documents: list[dict] = []

    for paper in papers:
        pmid = str(paper.get("pmid", ""))
        title = str(paper.get("title", ""))
        authors = str(paper.get("authors", ""))
        year = str(paper.get("year", ""))

        abstract = str(paper.get("abstract", "")).strip()
        body = str(paper.get("body", "")).strip()

        # Combine abstract and body; prefer abstract-only chunks when body is absent
        combined_text = (abstract + " " + body).strip() if body else abstract

        if not combined_text:
            logger.debug("Skipping PMID %s — no text content.", pmid)
            continue

        chunks = chunk_text(combined_text)
        for i, chunk in enumerate(chunks):
            doc_id = f"{pmid}_chunk_{i}" if pmid else f"unknown_{len(documents)}_chunk_{i}"
            documents.append(
                {
                    "id": doc_id,
                    "text": chunk,
                    "title": title,
                    "authors": authors,
                    "year": year,
                    "pmid": pmid,
                }
            )

    logger.info("Generated %d chunks from %d papers.", len(documents), len(papers))
    store.add_documents(documents)
    total = store.count()
    logger.info("Vector store now contains %d documents.", total)
    return len(documents)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


if __name__ == "__main__":
    n = ingest_papers(DEFAULT_PAPERS_PATH)
    print(f"Ingested {n} chunks from {DEFAULT_PAPERS_PATH}")
