from app import app
from flask import Flask, url_for, flash, redirect, render_template, request
from models import user_service
from db import db


@app.route("/login", methods=["POST", "GET"])
def login():
    username = request.form["username"]
    password = request.form["password"]
    if user_service.login(username, password, db):
        flash("Bienvenido de nuevo", "message")
        return redirect(url_for("index"))
    else:
        flash("Error al iniciar sesión", "error")
        return redirect(url_for("index"))


@app.route("/logout")
def logout():
    user_service.logout()
    flash("Sesión cerrada", "message")
    return redirect(url_for("index"))


@app.route("/register")
def register():
    return render_template("register.html")


@app.route("/new_user", methods=["POST", "GET"])
def new_user():
    username = request.form["username"]
    password = request.form["password"]
    if user_service.register(username, password, db):
        flash("Registro exitoso", "message")
        return redirect(url_for("index"))
    else:
        flash("Registro fallido", "message")
        return redirect(url_for("register"))
