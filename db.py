from app import app
from flask_sqlalchemy import SQLAlchemy
from os import getenv

app.config["SQLALCHEMY_DATABASE_URI"] = getenv("DATABASE_URL")
app.secret_key = getenv("SECRET_KEY")
db = SQLAlchemy(app)

# Ensure messages table has an attachment column (SQLite ALTER TABLE ADD COLUMN is safe)
try:
	with app.app_context():
		res = db.engine.execute("PRAGMA table_info(messages)").fetchall()
		cols = [r[1] for r in res]
		if 'attachment' not in cols:
			db.engine.execute("ALTER TABLE messages ADD COLUMN attachment TEXT")
except Exception:
	# ignore if DB missing or other DB types
	pass
