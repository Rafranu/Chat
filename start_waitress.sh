#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT_DIR"

if [ ! -d ".venv" ]; then
  echo ".venv no existe. Ejecuta ./init_db.sh primero." >&2
  exit 1
fi

source .venv/bin/activate
export DATABASE_URL=${DATABASE_URL:-sqlite:///chat.db}
export SECRET_KEY=${SECRET_KEY:-devkey}
echo "Iniciando Waitress en 0.0.0.0:8000"
exec waitress-serve --listen=0.0.0.0:8000 app:app
