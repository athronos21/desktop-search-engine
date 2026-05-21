#!/bin/bash
# Run the Desktop Search Engine
cd "$(dirname "$0")"
PYTHONPATH="$(pwd)/desktop_search" desktop_search/venv/bin/python desktop_search/gui.py
