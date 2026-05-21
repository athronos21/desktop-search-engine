"""
Search Engine: orchestrates the 7-stage IR pipeline.

Pipeline:
  Stage 1 — Document     : load file text
  Stage 2 — Tokenization : split into tokens
  Stage 3 — Normalization: remove stop words
  Stage 4 — Weighting    : compute TF-IDF scores
  Stage 5 — Stemming     : reduce to root forms
  Stage 6 — Indexing     : build inverted index
  Stage 7 — Query        : process and retrieve results
"""

import os
import json
import threading
from collections import defaultdict
from typing import Callable, List, Optional

from pipeline.stage1_document    import load_document
from pipeline.stage2_tokenization import tokenize
from pipeline.stage3_normalization import normalize
from pipeline.stage4_weighting   import compute_tf, compute_idf, compute_tfidf
from pipeline.stage5_stemming    import stem_all
from pipeline.stage6_indexing    import Index
from pipeline.stage7_query       import search as index_search

_DEFAULT_INDEX_PATH = os.path.join(
    os.path.expanduser("~"), ".desktop_search", "index.json"
)

# Supported file extensions
_SUPPORTED = {
    ".txt", ".md", ".rst", ".csv", ".log",
    ".py", ".js", ".ts", ".html", ".htm",
    ".css", ".json", ".xml", ".yaml", ".yml",
    ".ini", ".cfg", ".toml",
}


class SearchEngine:
    def __init__(self, index_path: str = _DEFAULT_INDEX_PATH) -> None:
        self._index_path = index_path
        self._index = Index()
        self._lock = threading.Lock()
        self._indexed_paths: set = set()
        self._load()

    # ------------------------------------------------------------------
    # Indexing
    # ------------------------------------------------------------------

    def _run_pipeline(self, filepath: str, text: str) -> None:
        """Run stages 2-6 on a document and add it to the index."""
        tokens  = tokenize(text)            # Stage 2
        normed  = normalize(tokens)         # Stage 3
        tf      = compute_tf(normed)        # Stage 4a
        idf     = compute_idf([normed])     # Stage 4b
        tfidf   = compute_tfidf(tf, idf)    # Stage 4c
        stemmed = stem_all(normed)          # Stage 5
        tf_s    = compute_tf(stemmed)
        idf_s   = compute_idf([stemmed])
        tfidf_s = compute_tfidf(tf_s, idf_s)
        snippet = text[:200].replace("\n", " ").strip()

        with self._lock:
            self._index.add_document(filepath, tfidf_s, snippet=snippet)
            self._indexed_paths.add(filepath)

    def index_directory(
        self,
        root: str,
        progress_cb: Optional[Callable[[str], None]] = None,
        done_cb: Optional[Callable[[int, int], None]] = None,
    ) -> None:
        """Index all supported files under root in a background thread."""

        def _run() -> None:
            count = 0
            for dirpath, dirnames, filenames in os.walk(root):
                dirnames[:] = [d for d in dirnames if not d.startswith(".")]
                for filename in filenames:
                    ext = os.path.splitext(filename)[1].lower()
                    if ext not in _SUPPORTED:
                        continue
                    filepath = os.path.join(dirpath, filename)
                    with self._lock:
                        if filepath in self._indexed_paths:
                            continue
                    try:
                        _, text = load_document(filepath)
                    except Exception:
                        continue
                    if not text.strip():
                        continue
                    if progress_cb:
                        progress_cb(filepath)
                    self._run_pipeline(filepath, text)
                    count += 1

            self._save()
            if done_cb:
                done_cb(count, self._index.vocab_size())

        threading.Thread(target=_run, daemon=True).start()

    def index_file(self, filepath: str) -> bool:
        """Index a single file. Returns True on success."""
        try:
            _, text = load_document(filepath)
        except Exception:
            return False
        if not text.strip():
            return False
        with self._lock:
            if filepath in self._indexed_paths:
                return False
        self._run_pipeline(filepath, text)
        self._save()
        return True

    def clear_index(self) -> None:
        with self._lock:
            self._index = Index()
            self._indexed_paths = set()
        self._save()

    # ------------------------------------------------------------------
    # Searching (Stage 7)
    # ------------------------------------------------------------------

    def search(self, query: str, mode: str = "AND") -> List[dict]:
        with self._lock:
            return index_search(self._index, query, mode=mode)

    # ------------------------------------------------------------------
    # Stats
    # ------------------------------------------------------------------

    def stats(self) -> dict:
        with self._lock:
            return {
                "documents": self._index.doc_count(),
                "terms":     self._index.vocab_size(),
                "index_path": self._index_path,
            }

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def _save(self) -> None:
        os.makedirs(os.path.dirname(self._index_path), exist_ok=True)
        data = {
            "indexed_paths": list(self._indexed_paths),
            "postings": {
                term: dict(docs)
                for term, docs in self._index._postings.items()
            },
            "docs": {str(k): v for k, v in self._index._docs.items()},
            "next_id": self._index._next_id,
        }
        with open(self._index_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def _load(self) -> None:
        if not os.path.exists(self._index_path):
            return
        try:
            with open(self._index_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self._indexed_paths = set(data.get("indexed_paths", []))
            self._index._next_id = data.get("next_id", 0)
            self._index._docs = {
                int(k): v for k, v in data.get("docs", {}).items()
            }
            restored = defaultdict(dict)
            for term, doc_scores in data.get("postings", {}).items():
                restored[term] = {int(doc_id): score
                                  for doc_id, score in doc_scores.items()}
            self._index._postings = restored
        except Exception:
            pass
