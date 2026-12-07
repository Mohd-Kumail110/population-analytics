#!/usr/bin/env bash
# Render build step: install deps, download World Bank data, import it, train the ML models.
set -euo pipefail
cd "$(dirname "$0")"

pip install -r requirements.txt
python scripts/fetch_worldbank.py
python -m app.cli import-all
python -m app.cli status
python -m app.ml.train
