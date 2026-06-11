from flask import Flask

app = Flask(__name__)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["TEMPLATES_AUTO_RELOAD"] = True
# Upload settings
import os
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Per-room queues for Server-Sent Events (in-memory)
from collections import defaultdict
import queue
# defaultdict of queue.Queue
app.room_queues = defaultdict(queue.Queue)

from views import routes