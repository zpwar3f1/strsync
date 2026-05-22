#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

echo "============================================================"
echo " STRSync - one-click demo"
echo "============================================================"

if ! command -v python3 >/dev/null 2>&1; then
    echo "Python 3 not installed. macOS: brew install python3"
    exit 1
fi

if [ ! -d .venv ]; then
    python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate

python -m pip install --quiet --upgrade pip
python -m pip install --quiet -r requirements.txt

echo "Generating mock iCal feeds ..."
python scripts/seed_data.py

echo "============================================================"
echo " Running STRSync (4 properties, 12 iCal feeds)"
echo "============================================================"
python scripts/run_sync.py

echo "============================================================"
echo " Done. Notion update payloads in data/notion/"
echo "============================================================"
