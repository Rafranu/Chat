#!/usr/bin/env bash
set -euo pipefail
# Minimal script to run gunicorn bound to 0.0.0.0:8000 for LAN testing
ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
source "$ROOT_DIR/.venv/bin/activate"
exec gunicorn --bind 0.0.0.0:8000 --workers 3 --timeout 120 app:app
