"""
Stage 7 — Query (IR Pipeline)
Processes a user query through the same pipeline stages and
retrieves ranked results from the index.

Query pipeline:
  raw query -> Tokenize -> Normalize -> Stem -> Lookup in Index -> Ranked Results
"""

import os
from typing import List

from pipeline.stage2_tokenization import tokenize
from pipeline.stage3_normalization import normalize
from pipeline.stage5_stemming import stem_all
from pipeline.stage6_indexing import Index


def process_query(query: str) -> List[str]:
    """
    Run a raw query string through the same preprocessing pipeline
    used during indexing: tokenize -> normalize -> stem.
    """
    tokens = tokenize(query)
    normalized = normalize(tokens)
    stemmed = stem_all(normalized)
    return stemmed


def search(index: Index, query: str, mode: str = "AND") -> List[dict]:
    """
    Execute a query against the index.

    Returns a list of result dicts sorted by relevance score:
      [{"rank": int, "doc_id": int, "score": float,
        "path": str, "snippet": str}, ...]
    """
    terms = process_query(query)
    if not terms:
        return []

    if mode == "OR":
        hits = index.search_or(terms)
    else:
        hits = index.search_and(terms)

    results = []
    for rank, (doc_id, score) in enumerate(hits, start=1):
        doc = index.get_doc(doc_id)
        if doc:
            path = doc["path"]
            results.append(
                {
                    "rank": rank,
                    "doc_id": doc_id,
                    "score": score,
                    "path": path,
                    "title": os.path.basename(path),
                    "snippet": doc.get("snippet", ""),
                    "query_terms": terms,
                }
            )
    return results
