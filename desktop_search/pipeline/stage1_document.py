"""
Stage 1 — Document
Reads raw documents from disk and returns their text content.
"""

import os
from typing import Tuple


def load_document(filepath: str) -> Tuple[str, str]:
    """
    Load a .txt document from disk.
    Returns (filename, raw_text).
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Document not found: {filepath}")

    with open(filepath, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()

    filename = os.path.basename(filepath)
    return filename, text
