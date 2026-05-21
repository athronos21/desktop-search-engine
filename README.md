# 🔍 SearchDesk — Desktop Search Engine

> A fully local, privacy-first desktop search engine built in Python.  
> Index your files, search instantly, and rank results by relevance — all offline.

---

## 📋 Table of Contents

- [Overview](#overview)
- [IR Pipeline](#ir-pipeline)
- [Features](#features)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [How to Run](#how-to-run)
- [How to Use](#how-to-use)
- [Search Modes](#search-modes)
- [Sort Options](#sort-options)
- [Supported File Types](#supported-file-types)
- [Sample Documents](#sample-documents)
- [Testing](#testing)
- [Architecture](#architecture)

---

## Overview

**SearchDesk** is a desktop-based Information Retrieval (IR) system that implements the classic search engine pipeline from scratch — tokenization, normalization, stemming, TF-IDF weighting, and an inverted index — wrapped in a clean dark-themed GUI.

No internet connection required. No data leaves your machine.

---

## IR Pipeline

The engine follows the 7-stage IR pipeline:

```
┌─────────────┐    ┌──────────────┐    ┌───────────────┐    ┌───────────┐
│  Stage 1    │    │   Stage 2    │    │    Stage 3    │    │  Stage 4  │
│  Document   │───▶│ Tokenization │───▶│ Normalization │───▶│ Weighting │
│  (load)     │    │ (split text) │    │ (stop words)  │    │ (TF-IDF)  │
└─────────────┘    └──────────────┘    └───────────────┘    └───────────┘
                                                                    │
                                                                    ▼
┌─────────────┐    ┌──────────────┐    ┌───────────────────────────┐
│  Stage 7    │    │   Stage 6    │    │         Stage 5           │
│   Query     │◀───│   Indexing   │◀───│         Stemming          │
│ (retrieve)  │    │ (inv. index) │    │    (Porter Stemmer)       │
└─────────────┘    └──────────────┘    └───────────────────────────┘
```

| Stage | Module | What it does |
|-------|--------|-------------|
| 1 | `stage1_document.py` | Loads raw text from disk |
| 2 | `stage2_tokenization.py` | Splits text into word tokens using regex |
| 3 | `stage3_normalization.py` | Removes stop words, enforces lowercase |
| 4 | `stage4_weighting.py` | Computes TF-IDF scores per term |
| 5 | `stage5_stemming.py` | Reduces words to root form (Porter Stemmer) |
| 6 | `stage6_indexing.py` | Builds inverted index: `term → {doc_id: score}` |
| 7 | `stage7_query.py` | Processes query through same pipeline, retrieves ranked results |

### Stemming Examples

| Original | Stemmed |
|----------|---------|
| information | inform |
| indexing | index |
| retrieval | retriev |
| running | run |
| documents | document |
| stemming | stem |

---

## Features

- **Full IR pipeline** — tokenize → normalize → weight → stem → index → query
- **TF-IDF ranking** — results sorted by relevance score, not just keyword match
- **Boolean search** — AND (all terms) or OR (any term) modes
- **Sort controls** — sort results by Score, Name, or Path in ascending/descending order
- **Persistent index** — index saved to `~/.desktop_search/index.json`, survives restarts
- **Add Folder** — recursively crawl and index an entire directory
- **Add File(s)** — pick individual files with a type-filtered file dialog
- **Preview panel** — see a text snippet of the selected result
- **Open file** — double-click any result to open it with your system's default app
- **Dark theme** — clean dark UI built with Tkinter

---

## Project Structure

```
Desktop based search engine/
├── run.sh                          ← Launch script
├── SearchDesk.desktop              ← Desktop shortcut (Linux)
├── README.md                       ← This file
│
└── desktop_search/
    ├── gui.py                      ← Tkinter GUI (main window)
    ├── engine.py                   ← Orchestrates all 7 pipeline stages
    ├── requirements.txt            ← Python dependencies
    ├── test_multi.py               ← Multi-document test suite
    │
    ├── pipeline/                   ← IR pipeline stages
    │   ├── stage1_document.py      ← Load document from disk
    │   ├── stage2_tokenization.py  ← Tokenize raw text
    │   ├── stage3_normalization.py ← Remove stop words
    │   ├── stage4_weighting.py     ← TF-IDF scoring
    │   ├── stage5_stemming.py      ← Porter stemming (NLTK)
    │   ├── stage6_indexing.py      ← Inverted index with TF-IDF weights
    │   └── stage7_query.py         ← Query processing & ranked retrieval
    │
    └── sample_docs/                ← Sample documents for testing
        ├── sample.txt              ← Information Retrieval concepts
        ├── python_programming.txt  ← Python language overview
        ├── machine_learning.txt    ← ML fundamentals
        └── databases.txt           ← Database systems overview
```

---

## Installation

### Prerequisites
- Python 3.10 or higher
- Linux / macOS / Windows

### Steps

**1. Clone or download the project**
```bash
cd "Desktop based search engine"
```

**2. Create a virtual environment**
```bash
python3 -m venv desktop_search/venv
```

**3. Install dependencies**
```bash
desktop_search/venv/bin/pip install nltk
```

**4. Download NLTK data (dictionaries)**
```bash
desktop_search/venv/bin/python -c "
import nltk
nltk.download('stopwords')
nltk.download('punkt')
nltk.download('punkt_tab')
"
```

---

## How to Run

### Option 1 — Shell script (recommended)
```bash
./run.sh
```

### Option 2 — Direct command
```bash
PYTHONPATH="$(pwd)/desktop_search" desktop_search/venv/bin/python desktop_search/gui.py
```

### Option 3 — Desktop shortcut
Double-click `SearchDesk.desktop` in your file manager.

---

## How to Use

```
┌─────────────────────────────────────────────────────────────────┐
│  🔍 SearchDesk          [Search bar..................] [Search]  │
├──────────────┬──────────────────────────────────────────────────┤
│  SEARCH MODE │  Sort: ● Score  ○ Name  ○ Path   [↓ Desc]       │
│  ● AND       │  ┌────┬──────────────┬────────┬──────────────┐  │
│  ○ OR        │  │ #  │  File Name   │ Score  │  Full Path   │  │
│              │  ├────┼──────────────┼────────┼──────────────┤  │
│  ADD TO INDEX│  │ 1  │ sample.txt   │ 0.0570 │ /path/...    │  │
│  [Add Folder]│  │ 2  │ databases... │ 0.0442 │ /path/...    │  │
│  [Add File ] │  └────┴──────────────┴────────┴──────────────┘  │
│              ├──────────────────────────────────────────────────┤
│  INDEX STATS │  PREVIEW  sample.txt                             │
│  Docs:  4    │  Title: Introduction to Information Retrieval... │
│  Terms: 291  │                                                  │
│  [Clear All] │                                                  │
└──────────────┴──────────────────────────────────────────────────┘
```

**Step-by-step:**

1. **Index your files**
   - Click **📂 Add Folder…** → select any folder → indexing runs in background
   - Click **📄 Add File(s)…** → pick one or more files directly

2. **Search**
   - Type a query in the search bar
   - Press **Enter** or click **Search**

3. **Browse results**
   - Results appear ranked by TF-IDF score
   - Click a result to see a text preview below

4. **Open a file**
   - Double-click any result to open it with your system's default application

5. **Sort results**
   - Use the **Sort** radio buttons to sort by Score / Name / Path
   - Click **↓ Desc / ↑ Asc** to toggle direction
   - Click any column header to sort by that column

---

## Search Modes

| Mode | Behaviour | Example |
|------|-----------|---------|
| **AND** | All query terms must appear in the document | `python machine learning` → only docs with all 3 terms |
| **OR** | Any query term may appear | `python database` → docs with either word |

---

## Sort Options

| Sort By | Description |
|---------|-------------|
| **Score** | TF-IDF relevance score (default — most relevant first) |
| **Name** | Alphabetical by filename |
| **Path** | Alphabetical by full file path |

Click the **↓ Desc / ↑ Asc** button or any column header to reverse the order.

---

## Supported File Types

| Category | Extensions |
|----------|-----------|
| Text | `.txt` `.md` `.rst` `.csv` `.log` |
| Source code | `.py` `.js` `.ts` `.html` `.htm` `.css` |
| Data / Config | `.json` `.yaml` `.yml` `.xml` `.toml` `.ini` `.cfg` |
| Documents (optional) | `.pdf` (requires PyMuPDF) · `.docx` (requires python-docx) |

---

## Sample Documents

Four sample documents are included in `desktop_search/sample_docs/`:

| File | Topic | Key terms |
|------|-------|-----------|
| `sample.txt` | Information Retrieval | inverted index, TF-IDF, stemming, tokenization |
| `python_programming.txt` | Python language | django, flask, numpy, pandas, pip |
| `machine_learning.txt` | ML fundamentals | neural network, supervised, clustering, SVM |
| `databases.txt` | Database systems | SQL, NoSQL, MongoDB, Redis, ACID |

**Try these queries after indexing `sample_docs/`:**

```
inverted index          → sample.txt
python django flask     → python_programming.txt
machine learning neural → machine_learning.txt
SQL database relational → databases.txt
artificial intelligence → python + ML docs (OR mode)
```

---

## Testing

Run the full multi-document test suite:

```bash
PYTHONPATH="$(pwd)/desktop_search" desktop_search/venv/bin/python desktop_search/test_multi.py
```

Expected output:
```
ALL TESTS PASSED ✓
```

Tests cover:
- Indexing 4 different documents
- 7 targeted search queries (AND + OR)
- Cross-document OR retrieval with ranking
- Correct miss for out-of-vocabulary query
- Index persistence (save → reload → search)

---

## Architecture

### Inverted Index Structure

```
term      →  { doc_id: tfidf_score }

"index"   →  { 0: 0.039474 }
"invert"  →  { 0: 0.017544 }
"python"  →  { 1: 0.045000 }
"neural"  →  { 2: 0.031200 }
"sql"     →  { 3: 0.052100 }
```

### TF-IDF Formula

```
TF(t, d)  = count(t in d) / total_terms(d)
IDF(t)    = log((1 + N) / (1 + df(t))) + 1
TF-IDF    = TF × IDF
```

Where `N` = total documents, `df(t)` = documents containing term `t`.

### Index Persistence

The index is saved as JSON to `~/.desktop_search/index.json` after every indexing operation and loaded automatically on startup.

---

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `nltk` | 3.9.4 | Porter Stemmer + stop-word dictionary |
| `tkinter` | stdlib | GUI framework |
| `PyMuPDF` | optional | PDF text extraction |
| `python-docx` | optional | DOCX text extraction |

---

*Built with Python 3.12 · Tkinter · NLTK*
