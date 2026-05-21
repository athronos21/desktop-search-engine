"""
Stage 6 — Indexing
Builds an inverted index from stemmed terms.

Structure:
  term  ->  { doc_id: tfidf_score, ... }

Also stores document metadata and supports ranked retrieval
(results sorted by TF-IDF score).
"""

from collections import defaultdict
from typing import Dict, List, Optional, Tuple


class Index:
    def __init__(self) -> None:
        # term -> {doc_id: tfidf_score}
        self._postings: Dict[str, Dict[int, float]] = defaultdict(dict)
        # doc_id -> metadata dict
        self._docs: Dict[int, dict] = {}
        self._next_id = 0

    def add_document(
        self,
        path: str,
        tfidf: Dict[str, float],
        snippet: str = "",
    ) -> int:
        """Add a document and its TF-IDF weights to the index."""
        doc_id = self._next_id
        self._next_id += 1
        self._docs[doc_id] = {"path": path, "snippet": snippet}

        for term, score in tfidf.items():
            self._postings[term][doc_id] = score

        return doc_id

    def search_and(self, terms: List[str]) -> List[Tuple[int, float]]:
        """
        Boolean AND: return docs containing ALL terms,
        ranked by sum of TF-IDF scores.
        """
        if not terms:
            return []

        sets = [set(self._postings.get(t, {}).keys()) for t in terms]
        common = sets[0]
        for s in sets[1:]:
            common &= s

        ranked = []
        for doc_id in common:
            score = sum(self._postings[t].get(doc_id, 0.0) for t in terms)
            ranked.append((doc_id, round(score, 6)))

        return sorted(ranked, key=lambda x: x[1], reverse=True)

    def search_or(self, terms: List[str]) -> List[Tuple[int, float]]:
        """
        Boolean OR: return docs containing ANY term,
        ranked by sum of TF-IDF scores.
        """
        if not terms:
            return []

        scores: Dict[int, float] = defaultdict(float)
        for term in terms:
            for doc_id, score in self._postings.get(term, {}).items():
                scores[doc_id] += score

        return sorted(scores.items(), key=lambda x: x[1], reverse=True)

    def get_doc(self, doc_id: int) -> Optional[dict]:
        return self._docs.get(doc_id)

    def posting_list(self, term: str) -> Dict[int, float]:
        """Return the posting list for a term."""
        return dict(self._postings.get(term, {}))

    def vocab_size(self) -> int:
        return len(self._postings)

    def doc_count(self) -> int:
        return len(self._docs)
