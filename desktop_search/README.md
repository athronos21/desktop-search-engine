# Desktop Search Engine

A local file search engine built in Python, implementing the classic IR pipeline from the diagram:

```
Documents → Tokenizer → Linguistic Preprocessor → Indexer → Inverted Index
```

## Features

- Crawls any folder recursively (txt, md, py, js, html, json, yaml, pdf, docx, and more)
- Tokenizes text and applies stemming + stop-word removal (NLTK Porter Stemmer)
- Builds a persistent inverted index saved to `~/.desktop_search/index.json`
- Boolean AND / OR search modes
- Dark-themed Tkinter GUI with file preview snippets
- Double-click a result to open the file with your system's default app

## Setup

```bash
cd desktop_search
pip install -r requirements.txt
```

Optional (for PDF and DOCX support):
```bash
pip install PyMuPDF python-docx
```

## Run

```bash
python gui.py
```

## Usage

1. Click **Index Folder…** and pick a directory — indexing runs in the background.
2. Type a query in the search bar and press **Enter** or click **Search**.
3. Switch between **AND** (all terms must match) and **OR** (any term matches).
4. Click a result to see a text preview; double-click to open the file.
5. **Clear Index** resets everything.

## Architecture

| Module | Role |
|---|---|
| `indexer/tokenizer.py` | Splits text into lowercase word tokens |
| `indexer/linguistic_processor.py` | Removes stop words, applies Porter stemming |
| `indexer/inverted_index.py` | Builds & queries the inverted index; JSON persistence |
| `crawler.py` | Walks directories, extracts text from files |
| `engine.py` | Orchestrates the pipeline; thread-safe indexing |
| `gui.py` | Tkinter desktop UI |
