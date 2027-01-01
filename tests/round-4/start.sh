#!/bin/bash
# Starts the pretend home. Everything stays inside this folder.
cd "$(dirname "$0")" || exit 1
PY=""
for p in python3.13 python3.12 python3.11 python3.14 python3 /opt/homebrew/bin/python3 "$HOME/miniconda3/bin/python3" "$HOME/anaconda3/bin/python3" "$HOME/miniforge3/bin/python3" /opt/miniconda3/bin/python3 /opt/anaconda3/bin/python3; do
  if command -v "$p" >/dev/null 2>&1 && "$p" -c 'import sys; sys.exit(sys.version_info < (3, 11))' 2>/dev/null; then PY="$p"; break; fi
done
[ -n "$PY" ] || { echo "This needs Python 3.11 or newer. Install it from https://www.python.org/downloads/ and run this again."; exit 1; }
[ -x venv/bin/python ] || "$PY" -m venv venv || exit 1
venv/bin/python -c "import pyhap, pyqrcode, base36" 2>/dev/null || { echo "Installing (about one minute, first time only)..."; venv/bin/python -m pip install -q --upgrade pip; venv/bin/python -m pip install -q "HAP-python[QRCode]==6.0.3" || exit 1; }
[ "$(uname)" = "Darwin" ] && (sleep 3; open "http://127.0.0.1:${WEB_PORT:-8765}") &
exec venv/bin/python pretend_home.py
