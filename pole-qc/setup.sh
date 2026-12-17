#!/usr/bin/env bash
# One-time setup on macOS / Linux. pdftotext: `brew install poppler` or `sudo apt install poppler-utils`.
set -e
cd "$(dirname "$0")"
python3 -m venv .venv
.venv/bin/pip install -q -r requirements.txt
command -v pdftotext >/dev/null || echo "WARNING: pdftotext not found - install poppler (see above)"
.venv/bin/python -m pytest -q tests
echo "Setup done. Run: .venv/bin/python qc.py help"
