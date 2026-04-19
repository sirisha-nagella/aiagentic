"""
Fetches diabetes research papers from PubMed Central and saves them as raw JSON.

Usage:
    python -m backend.data.fetch_pubmed
    # or directly:
    python backend/data/fetch_pubmed.py
"""
import json
import logging
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)

BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
REQUEST_TIMEOUT = 30  # seconds
BATCH_SIZE = 50  # PMIDs per efetch call
RATE_LIMIT_DELAY = 0.34  # seconds between batches (~3 req/s as per NCBI guidelines)


# ---------------------------------------------------------------------------
# Search
# ---------------------------------------------------------------------------


def search_pubmed(query: str, max_results: int = 200) -> list[str]:
    """
    Search PubMed for *query* and return up to *max_results* PMIDs.
    """
    url = f"{BASE_URL}/esearch.fcgi"
    params = {
        "db": "pubmed",
        "term": query,
        "retmax": max_results,
        "retmode": "json",
        "sort": "relevance",
    }

    logger.info("Searching PubMed for: %r (max_results=%d)", query, max_results)
    response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()

    data = response.json()
    pmids: list[str] = data.get("esearchresult", {}).get("idlist", [])
    logger.info("Found %d PMIDs", len(pmids))
    return pmids


# ---------------------------------------------------------------------------
# Fetch abstracts
# ---------------------------------------------------------------------------


def _parse_author_list(article_elem: ET.Element) -> str:
    """Extract author names from an Article XML element."""
    authors: list[str] = []
    author_list = article_elem.find(".//AuthorList")
    if author_list is None:
        return ""
    for author in author_list.findall("Author"):
        last = author.findtext("LastName", "")
        fore = author.findtext("ForeName", "")
        initials = author.findtext("Initials", "")
        if last:
            name = last
            if fore:
                name += f" {fore}"
            elif initials:
                name += f" {initials}"
            authors.append(name)
    return ", ".join(authors[:5]) + (" et al." if len(authors) > 5 else "")


def _parse_abstract(article_elem: ET.Element) -> str:
    """Concatenate all AbstractText elements."""
    parts: list[str] = []
    abstract_elem = article_elem.find(".//Abstract")
    if abstract_elem is None:
        return ""
    for at in abstract_elem.findall("AbstractText"):
        label = at.get("Label", "")
        text = (at.text or "").strip()
        if text:
            parts.append(f"{label}: {text}" if label else text)
    return " ".join(parts)


def _parse_year(article_elem: ET.Element) -> str:
    """Extract the publication year."""
    # Try PubDate > Year
    year = article_elem.findtext(".//PubDate/Year", "")
    if not year:
        # MedlineDate fallback (e.g. "2023 Jan-Feb")
        med_date = article_elem.findtext(".//PubDate/MedlineDate", "")
        year = med_date[:4] if med_date else ""
    return year


def fetch_abstracts(pmids: list[str]) -> list[dict]:
    """
    Fetch full metadata (title, abstract, authors, year, journal) for a list of PMIDs.

    Processes PMIDs in batches to respect NCBI rate limits.
    """
    if not pmids:
        return []

    url = f"{BASE_URL}/efetch.fcgi"
    papers: list[dict] = []

    for batch_start in range(0, len(pmids), BATCH_SIZE):
        batch = pmids[batch_start : batch_start + BATCH_SIZE]
        logger.info(
            "Fetching batch %d–%d (%d PMIDs)",
            batch_start + 1,
            batch_start + len(batch),
            len(batch),
        )
        params = {
            "db": "pubmed",
            "id": ",".join(batch),
            "retmode": "xml",
            "rettype": "abstract",
        }

        try:
            response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
        except requests.RequestException as exc:
            logger.error("Request failed for batch starting at %d: %s", batch_start, exc)
            time.sleep(RATE_LIMIT_DELAY * 3)
            continue

        try:
            root = ET.fromstring(response.content)
        except ET.ParseError as exc:
            logger.error("XML parse error for batch %d: %s", batch_start, exc)
            time.sleep(RATE_LIMIT_DELAY)
            continue

        for article_elem in root.findall(".//PubmedArticle"):
            medline = article_elem.find("MedlineCitation")
            if medline is None:
                continue

            pmid = medline.findtext("PMID", "")
            article = medline.find("Article")
            if article is None:
                continue

            title = article.findtext("ArticleTitle", "").strip()
            abstract = _parse_abstract(article)
            authors = _parse_author_list(article)
            year = _parse_year(article)
            journal = article.findtext(".//Journal/Title", "").strip()

            if not abstract:
                logger.debug("Skipping PMID %s — no abstract", pmid)
                continue

            papers.append(
                {
                    "pmid": pmid,
                    "title": title,
                    "abstract": abstract,
                    "authors": authors,
                    "year": year,
                    "journal": journal,
                    "body": "",  # PMC full-text not fetched in this script
                }
            )

        # Respect NCBI rate limits
        time.sleep(RATE_LIMIT_DELAY)

    logger.info("Successfully parsed %d papers with abstracts", len(papers))
    return papers


# ---------------------------------------------------------------------------
# Save
# ---------------------------------------------------------------------------


def save_raw(papers: list[dict], output_path: str) -> None:
    """Save *papers* as a JSON file at *output_path*."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(papers, indent=2, ensure_ascii=False), encoding="utf-8")
    logger.info("Saved %d papers to %s", len(papers), out)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


if __name__ == "__main__":
    QUERY = (
        "diabetes mellitus management treatment complications blood glucose HbA1c "
        "insulin resistance type 2 diabetes prevention glycaemic control"
    )
    OUTPUT_PATH = "backend/data/raw/diabetes_papers.json"

    pmids = search_pubmed(QUERY, max_results=200)
    if not pmids:
        logger.warning("No PMIDs returned — check your network connection and query.")
    else:
        papers = fetch_abstracts(pmids)
        save_raw(papers, OUTPUT_PATH)
        print(f"Saved {len(papers)} papers to {OUTPUT_PATH}")
