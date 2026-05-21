"""
Stage 5 — Stemming
Reduces words to their root/base form so morphological variants
map to the same index entry.

Uses NLTK Porter Stemmer when available; falls back to a simple
suffix-stripping algorithm otherwise.

Examples:
  running   -> run
  indexing  -> index
  retrieval -> retriev
  documents -> document
"""

from typing import List

try:
    import nltk
    from nltk.stem import PorterStemmer

    nltk.download("punkt", quiet=True)
    _stemmer = PorterStemmer()
    NLTK_AVAILABLE = True
except ImportError:
    _stemmer = None
    NLTK_AVAILABLE = False


def _fallback_stem(word: str) -> str:
    """Minimal suffix stripping when NLTK is unavailable."""
    for suffix in ("ing", "tion", "ness", "ment", "ation", "ed", "er", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[: -len(suffix)]
    return word


def stem(word: str) -> str:
    """Stem a single word to its root form."""
    if NLTK_AVAILABLE and _stemmer:
        return _stemmer.stem(word)
    return _fallback_stem(word)


def stem_all(tokens: List[str]) -> List[str]:
    """Apply stemming to every token in the list."""
    return [stem(t) for t in tokens]
