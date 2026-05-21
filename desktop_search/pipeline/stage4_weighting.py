"""
Stage 4 — Weighting (TF-IDF)
Assigns importance scores to terms within documents.

  TF  (Term Frequency)         = count(term in doc) / total_terms_in_doc
  IDF (Inverse Doc Frequency)  = log(total_docs / docs_containing_term)
  TF-IDF                       = TF * IDF

Higher TF-IDF means the term is frequent in this document but rare overall.
"""

import math
from collections import Counter
from typing import Dict, List


def compute_tf(terms: List[str]) -> Dict[str, float]:
    """
    Compute Term Frequency for a single document.
    TF(t) = count(t) / total_terms
    """
    if not terms:
        return {}
    counts = Counter(terms)
    total = len(terms)
    return {term: count / total for term, count in counts.items()}


def compute_idf(documents: List[List[str]]) -> Dict[str, float]:
    """
    Compute Inverse Document Frequency across a corpus.
    IDF(t) = log((1 + N) / (1 + df(t))) + 1   [smoothed]

    N   = total number of documents
    df  = number of documents containing the term
    """
    N = len(documents)
    df: Dict[str, int] = {}

    for doc_terms in documents:
        for term in set(doc_terms):
            df[term] = df.get(term, 0) + 1

    idf = {}
    for term, freq in df.items():
        idf[term] = math.log((1 + N) / (1 + freq)) + 1

    return idf


def compute_tfidf(
    tf: Dict[str, float], idf: Dict[str, float]
) -> Dict[str, float]:
    """
    Combine TF and IDF into a TF-IDF score per term.
    """
    return {
        term: round(tf_val * idf.get(term, 1.0), 6)
        for term, tf_val in tf.items()
    }


def top_terms(tfidf: Dict[str, float], n: int = 10) -> List[tuple]:
    """Return the top-n terms by TF-IDF score."""
    return sorted(tfidf.items(), key=lambda x: x[1], reverse=True)[:n]
