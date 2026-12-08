from flask import Blueprint, render_template, request, session, redirect, url_for, flash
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
            if row[0] == username and check_password_hash(row[1],password):
                session["user"] = username
                return redirect(url_for("main.index"))
            else:
                error = "Invalid username or password"

    return render_template("login.html", error=error)

@bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("main.index"))

@bp.route("/register", methods=["GET","POST"])
def register():
    error = None

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        fname = request.form.get("fname")
        lname = request.form.get("lname")

        if not username or not password or not fname or not lname:
            error = "All fields are required"
            return redirect(url_for("main.register"), error=error)

        password = generate_password_hash(password)
        conn = get_db()

        try:
            with conn:
                cursor = conn.execute(
                    "INSERT INTO players (firstName, lastName, teamID, LFT) VALUES (?, ?, NULL, 0)",
                    (fname, lname)
                )
                player_id = cursor.lastrowid

                conn.execute(
                    "INSERT INTO users (playerID, email, passwordHash, accountType) VALUES (?, ?, ?, ?)",
                    (player_id, username, password, "player")
                )

            flash("Account created! Please sign in.")
            return redirect(url_for("main.login"))
        except sqlite3.IntegrityError:
            error="Account already exists. Please choose another."
            return redirect(url_for("main.register"))
        finally: conn.close()

    return render_template("register.html", error=error)

@bp.route("/account")
def account():
    if "user" not in session:
        return redirect(url_for("main.login"))

    #put stuff here later
    #options change if account type is scorekeeper or admin
    #player accounts can change looking for team stuff
    #team captains can change team info 
    #so on and so on

    return render_template("account.html")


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