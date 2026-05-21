"""
Stage 2 — Tokenization
Splits raw text into a stream of word tokens.
"""

import re
from typing import List


def tokenize(text: str) -> List[str]:
    """
    Split raw text into lowercase word tokens.
    Strips punctuation, numbers, and whitespace.

    Example:
        "Friends, Romans, countrymen!" -> ['friends', 'romans', 'countrymen']
    """
    tokens = re.findall(r"[a-zA-Z]+", text.lower())
    return tokens
