from flask import Blueprint, render_template, request, session, redirect, url_for
from .db import get_db #this is here to test db works
import sqlite3

bp = Blueprint("main", __name__)

@bp.route("/")
def index():
    return render_template("index.html")

@bp.route("/login", methods=["GET","POST"])
def login():
    error = None
    users = get_db().execute(
        "SELECT email, passwordHash FROM Users"
    ).fetchall()

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        for row in users:
            if row[0] == username and row[1] == password:
                session["user"] = username
                return redirect(url_for("main.index"))
            else:
                error = "Invalid username or password"

    testusers = get_db().execute(
        "SELECT * FROM Users"
    ).fetchall()
    return render_template("login.html", users=testusers, error=error)

@bp.route("/testdata")
def testdata():
    rows = get_db().execute(
        "SELECT * FROM test_table"
    ).fetchall()
    return {"test data": [dict(r) for r in rows]}