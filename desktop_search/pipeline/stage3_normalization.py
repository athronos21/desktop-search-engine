"""
Stage 3 — Normalization
Cleans and standardizes tokens:
  - Lowercasing (already done in tokenizer, enforced here)
  - Stop-word removal
  - Short token filtering (length < 2)
"""

from typing import List

# Common English stop words
STOP_WORDS = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to",
    "for", "of", "with", "by", "from", "is", "was", "are", "were",
    "be", "been", "being", "have", "has", "had", "do", "does", "did",
    "will", "would", "could", "should", "may", "might", "shall",
    "not", "no", "nor", "so", "yet", "both", "either", "neither",
    "this", "that", "these", "those", "it", "its", "as", "if",
    "i", "we", "you", "he", "she", "they", "me", "us", "him", "her",
    "then", "than", "also", "just", "about", "into", "over", "after",
    "such", "each", "which", "their", "there", "when", "where", "how",
    "all", "any", "can", "up", "out", "what", "who", "more", "same",
}


def normalize(tokens: List[str]) -> List[str]:
    """
    Normalize a token list:
      1. Enforce lowercase
      2. Remove stop words
      3. Drop tokens shorter than 2 characters

    Example:
        ['the', 'running', 'dogs', 'are', 'fast']
        -> ['running', 'dogs', 'fast']
    """
    result = []
    for token in tokens:
        token = token.lower()
        if token in STOP_WORDS:
            continue
        if len(token) < 2:
            continue
        result.append(token)
    return result
