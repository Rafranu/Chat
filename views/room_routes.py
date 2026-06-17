from app import app
from views import routes
from flask import Flask, url_for, flash, redirect, render_template, request, session
from models import room_service, subject_service
from db import db


@app.route("/create_room", methods=["POST", "GET"])
def create_room():
    routes.check_token()
    user_id = session["id"]
    room_name = request.form["room_name"]
    subject_id = request.form["subject_id"]

    if subject_service.has_right(user_id, subject_id, db):

        if room_service.create_room(user_id, room_name, subject_id, db):
            flash("Sala creada", "message")
            return redirect(url_for("subject", id=subject_id))

        else:
            flash("Problema al crear la sala", "error")
            return redirect(url_for("subject", id=subject_id))
    else:
        flash("Problema al crear la sala", "error")
        return redirect(url_for("subject", id=subject_id))


def _room_context(room_id, name, owner, messages=None):
    subject_id = room_service.get_subject(room_id, db)
    subject_data = subject_service.get_subject(subject_id, db)
    subject_name = subject_data[1] if subject_data else ""
    rooms = subject_service.get_rooms(subject_id, db)
    subjects = subject_service.get_subjects(db)
    ctx = dict(
        id=room_id,
        name=name,
        owner=owner,
        subject_id=subject_id,
        subject_name=subject_name,
        rooms=rooms,
        subjects=subjects,
    )
    if messages:
        ctx["messages"] = messages
    return ctx


@app.route("/room/id=<int:id>")
def room(id):
    user_id = session["id"]
    subject_id = room_service.get_subject(id, db)

    if subject_service.has_right(user_id, subject_id, db):

        roomData = room_service.get_room(id, db)
        if roomData:
            room_id = roomData[0]
            name = roomData[1]
            username = roomData[2]
            messages = room_service.get_messages(room_id, db)
            ctx = _room_context(room_id, name, username, messages if messages else None)
            return render_template("room.html", **ctx)
        else:
            flash("Sala no encontrada", "error")
            return redirect(url_for("subjects"))
    else:
        return redirect(url_for("subject", id=subject_id))


@app.route("/delete_room", methods=["GET", "POST"])
def delete_room():
    routes.check_token()
    user_id = session["id"]
    room_id = request.form["room_id"]
    if room_service.is_owner(user_id, room_id, db):
        if room_service.delete_room(room_id, db):
            flash("Sala eliminada", "message")
            return redirect(url_for("subjects"))
        else:
            flash("Error al eliminar la sala", "error")
            return redirect(url_for("subjects"))
    else:
        flash("Error al eliminar la sala", "error")
        return redirect(url_for("subjects"))
