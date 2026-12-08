from flask import Blueprint, render_template, request, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from .bracket import calculate_seeds, create_bracket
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

    # remove this stuff
    testusers = get_db().execute(
        "SELECT * FROM Users"
    ).fetchall()
    return render_template("login.html", users=testusers, error=error)

@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("main.index"))

@bp.route("/tournament")
def tournament():
    teams = get_db().execute(
        "SELECT teamID, teamName FROM teams"
    ).fetchall()
    matches = get_db().execute(
            "SELECT team1, team2, score1, score2, winningTeam FROM games"
        ).fetchall()

    teams = [dict(t) for t in teams]
    matches = [dict(m) for m in matches]
    
    seeds = calculate_seeds(teams, matches)
    bracket = create_bracket(seeds)
    
    return render_template("tournament.html", seeds=seeds, bracket=bracket)

@bp.route("/schedule")
def schedule():
    matches = get_db().execute(
            #SQL statement to get team names, scores, and winning team
            "SELECT t1.teamName AS team1, t2.teamName AS team2, g.date, g.score1, g.score2, tw.teamName AS winningTeam FROM games g JOIN teams t1 ON g.team1 = t1.teamID JOIN teams t2 ON g.team2 = t2.teamID LEFT JOIN teams tw ON g.winningTeam = tw.teamID ORDER BY g.date, g.gameID;"
        ).fetchall()
    
    return render_template("schedule.html", matches=[dict(m) for m in matches])