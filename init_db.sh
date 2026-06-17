#!/usr/bin/env bash
set -euo pipefail
# Init script: create .venv, install deps (use psycopg2-binary), create .env and sqlite DB
ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT_DIR"

PY=python3
if command -v python3.12 >/dev/null 2>&1; then
  PY=python3.12
elif command -v python3 >/dev/null 2>&1; then
  PY=python3
fi

if [ ! -d ".venv" ]; then
  echo "Creando entorno virtual .venv con $PY"
  $PY -m venv .venv
fi

source .venv/bin/activate
python -m pip install --upgrade pip wheel setuptools

# Install requirements but prefer psycopg2-binary to avoid native build
grep -v "^psycopg2==" requirements.txt > /tmp/reqs_no_psycopg2.txt || true
pip install -r /tmp/reqs_no_psycopg2.txt
pip install psycopg2-binary || true

# Create a simple .env file if missing
if [ ! -f .env ]; then
  cat > .env <<EOF
DATABASE_URL=sqlite:///chat.db
SECRET_KEY=$(python - <<'PY'
import secrets
print(secrets.token_hex(24))
PY
)
EOF
  echo "Archivo .env creado (DATABASE_URL=sqlite:///chat.db)"
fi

# Initialize SQLite DB from schema.sql (adapt SERIAL to INTEGER)
if [ ! -f chat.db ]; then
  echo "Creando chat.db desde schema.sql"
  sed -e 's/SERIAL/INTEGER/g' -e 's/INTEGER PRIMARY KEY/INTEGER PRIMARY KEY AUTOINCREMENT/g' schema.sql | sqlite3 chat.db
else
  echo "chat.db ya existe, no se sobrescribe"
fi

# Ensure admin user exists (Admin / 1234)
python - <<'PY'
import sqlite3
from werkzeug.security import generate_password_hash
conn = sqlite3.connect('chat.db')
cur = conn.cursor()
cur.execute("SELECT COUNT(*) FROM users WHERE username = ?", ('Admin',))
if cur.fetchone()[0] == 0:
    pw = generate_password_hash('1234')
    cur.execute("INSERT INTO users (username,password,role) VALUES (?,?,0)", ('Admin', pw))
    conn.commit()
    print('Usuario Admin creado (contraseña: 1234)')
else:
    print('Usuario Admin ya existe')
conn.close()
PY

echo "Inicialización completada. Activa el venv con: source .venv/bin/activate"
echo "Para arrancar en desarrollo: export FLASK_APP=app.py; flask run --host=127.0.0.1 --port=5000"
echo "Para producción ligera con Waitress: ./start_waitress.sh"
