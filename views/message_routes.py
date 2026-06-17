from app import app
from views import routes
from flask import Flask, url_for, flash, redirect, render_template, request, session, Response, stream_with_context, jsonify
from models import room_service, subject_service
from db import db
import os
import time
import uuid
from werkzeug.utils import secure_filename

# allowed extensions (basic)
ALLOWED_EXT = {"png", "jpg", "jpeg", "gif", "pdf", "txt", "zip", "doc", "docx"}


def wants_json():
    return (
        request.headers.get("X-Requested-With") == "XMLHttpRequest"
        or "application/json" in request.headers.get("Accept", "")
    )


def message_payload(row, username):
    created = row[4] if len(row) > 4 else None
    if created is not None:
        try:
            created_s = created.isoformat()
        except Exception:
            created_s = str(created)
    else:
        created_s = None
    attachment = row[5] if len(row) > 5 else None
    return {
        "id": row[0],
        "username": username,
        "content": row[3],
        "created_at": created_s,
        "attachment": attachment,
    }


@app.route("/send", methods=["POST"])
def send():
    routes.check_token()
    content = request.form["content"]
    room_id = request.form["room_id"]
    user_id = session["id"]
    subect_id = room_service.get_subject(room_id, db)

    if routes.word_too_long(content):
        if wants_json():
            return jsonify({"error": "El mensaje contiene una palabra demasiado larga"}), 400
        flash("El mensaje contiene una palabra demasiado larga", "message")
        return redirect(url_for("room", id=room_id))

    elif subject_service.has_right(user_id, subect_id, db):
        try:
            # handle optional file upload
            attachment_filename = None
            file = request.files.get('file') if 'file' in request.files else None
            if file and file.filename:
                name = secure_filename(file.filename)
                ext = name.rsplit('.', 1)[-1].lower() if '.' in name else ''
                if ext and ext in ALLOWED_EXT:
                    uniq = f"{int(time.time())}_{uuid.uuid4().hex}_"
                    filename = uniq + name
                    save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(save_path)
                    attachment_filename = filename

            # Use DB-default for created_at so this works on SQLite and Postgres
            if attachment_filename:
                sql = """INSERT INTO messages (user_id, room_id, content, visible, attachment)
                VALUES (:user_id, :room_id, :content, 1, :attachment)"""
                params = {"user_id": user_id, "room_id": room_id, "content": content.strip(), "attachment": attachment_filename}
            else:
                sql = """INSERT INTO messages (user_id, room_id, content, visible)
                VALUES (:user_id, :room_id, :content, 1)"""
                params = {"user_id": user_id, "room_id": room_id, "content": content.strip()}

            db.session.execute(sql, params)
            db.session.commit()
            # Push the newly created message to the room queue so SSE clients receive it
            try:
                sel = db.session.execute(
                    """SELECT messages.id, messages.user_id, messages.room_id, messages.content,
                       messages.created_at, messages.attachment, users.username
                       FROM messages
                       LEFT JOIN users ON messages.user_id = users.id
                       WHERE messages.room_id = :room_id ORDER BY messages.id DESC LIMIT 1""",
                    {"room_id": room_id},
                )
                row = sel.fetchone()
                if row:
                    msg = message_payload(row, row[6] or session.get("username"))
                    try:
                        app.room_queues[int(room_id)].put(msg)
                    except Exception:
                        pass
                    if wants_json():
                        return jsonify(msg)
            except Exception:
                pass
            # Debug: verify insert visible to this DB session
            try:
                res = db.session.execute(
                    "SELECT COUNT(*) FROM messages WHERE room_id = :room_id", {"room_id": room_id})
                count = res.fetchone()[0]
                print('DEBUG: messages in room', room_id, 'count=', count)
                try:
                    with open('/tmp/message_debug.log', 'a') as f:
                        f.write(f"room={room_id} count={count}\n")
                except Exception:
                    pass
            except Exception:
                import traceback
                traceback.print_exc()
        except Exception:
            import traceback
            traceback.print_exc()
            if wants_json():
                return jsonify({"error": "Error al enviar el mensaje"}), 500
            return redirect(url_for("subjects"))
        else:
            if wants_json():
                return jsonify({"error": "Mensaje enviado pero no se pudo recuperar"}), 500
            return redirect(url_for("room", id=room_id))
    else:
        if wants_json():
            return jsonify({"error": "Sin permiso"}), 403
        return redirect(url_for("subjects"))


@ app.route("/delete_message", methods=["GET", "POST"])
def delete_message():
    routes.check_token()
    user_id = session["id"]
    message_id = request.form["message_id"].strip()
    page = request.referrer
    try:
        if session["admin"]:
            sql = "UPDATE messages SET visible = 0 WHERE id = :id"
            db.session.execute(sql, {"id": message_id})
            db.session.commit()
        else:
            sql = "UPDATE messages SET visible = 0 WHERE id = :id AND user_id = :user_id"
            db.session.execute(sql, {"id": message_id, "user_id": user_id})
            db.session.commit()
    except Exception:
        if wants_json():
            return jsonify({"error": "Error al eliminar el mensaje"}), 500
        flash("Error al eliminar el mensaje", "error")
        return redirect(url_for("subjects"))
    else:
        if wants_json():
            return jsonify({"success": True, "message_id": message_id})
        flash("Mensaje eliminado", "message")
        return redirect(page)


@app.route("/result", methods=["GET"])
def result():
    if not session["username"]:
        return redirect(url_for(routes.search))

    username = session["username"]
    query = request.args["query"]

    sql = """SELECT username, room_name, content, messages.id AS messages_id FROM messages
        LEFT JOIN users ON messages.user_id = users.id LEFT JOIN rooms on messages.room_id = rooms.id
        WHERE lower(content) LIKE :query AND messages.visible = 1"""

    sql_not_admin = " AND username = :username"

    if session["admin"]:
        sql_query = db.session.execute(
            sql, {"query": "%"+query+"%"})
    else:
        sql2 = sql + sql_not_admin
        sql_query = db.session.execute(
            sql2, {"query": "%"+query.lower()+"%", "username": username})

    results = sql_query.fetchall()

    if not results:
        flash("Sin resultados", "message")
        return redirect(url_for("search"))
    else:
        return render_template("search.html", results=results, query=query)


@app.route('/messages/<int:room_id>.json', methods=['GET'])
def messages_json(room_id):
    # return messages for room as JSON for polling
    rows = room_service.get_messages(room_id, db)
    out = []
    for r in rows:
        # r: (content, username, datetime_or_None, message_id, attachment)
        created = r[2]
        if created is None:
            created_s = None
        else:
            try:
                created_s = created.isoformat()
            except Exception:
                created_s = str(created)

        out.append({
            'id': r[3],
            'username': r[1],
            'content': r[0],
            'created_at': created_s,
            'attachment': r[4] if len(r) > 4 else None
        })

    from flask import jsonify
    return jsonify(out)

@app.route('/stream/<int:room_id>')
def stream_messages(room_id):
    def event_stream(rid):
        q = app.room_queues[rid]
        while True:
            try:
                msg = q.get()
                import json
                yield f"data: {json.dumps(msg)}\n\n"
            except GeneratorExit:
                break
            except Exception:
                import time
                time.sleep(0.5)

    return Response(stream_with_context(event_stream(room_id)), mimetype='text/event-stream')
