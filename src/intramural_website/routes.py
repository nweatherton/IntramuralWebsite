from flask import Blueprint, render_template, request, session, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
from .bracket import calculate_seeds, make_tournament
from .db import get_db
import sqlite3

bp = Blueprint("main", __name__)

@bp.route("/")
def index():
    return render_template("index.html")

@bp.route("/login", methods=["GET","POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = (
            get_db().execute(
                "SELECT u.email, u.passwordHash, p.firstName, u.playerID FROM users u LEFT JOIN players p ON u.playerID = p.playerID WHERE email = ?",
                (username,),
            )
            .fetchone()
        )

        if user and check_password_hash(user[1], password):
            session["user"] = user[0]
            session["fname"] = user[2]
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

    email = session["user"]
    fname = session["fname"]

    account_type = get_db().execute(
        "SELECT accountType FROM users WHERE email = ?",
        (email,),
    ).fetchone()[0]

    captains = [row[0] for row in get_db().execute(
        "SELECT teamCaptain FROM teams"
    ).fetchall()]

    user_data = {}
    is_admin = False
    is_scorekeeper = False

    #check if player, then if captain
    if account_type == "player":
        user_data["playerID"] = get_db().execute(
            "SELECT playerID FROM users WHERE email = ?",
            (email,),
        ).fetchone()[0]
        if user_data["playerID"] in captains:
            user_data["captain"] = True
        else: user_data["captain"] = False
        user_data["team_info"] = get_db().execute(
            "SELECT * FROM teams WHERE teamID = (SELECT teamID FROM players WHERE playerID = ?)",
            (user_data["playerID"],),
        ).fetchone()

    #gotta add admin/scorekeeper account paegs
    if account_type == "admin":
        is_admin = True

    if account_type == "scorekeeper":
        is_scorekeeper = True

    games = get_db().execute(
        "SELECT g.gameID, t1.teamName AS team1_name, t2.teamName AS team2_name, g.score1, g.score2 FROM games g JOIN teams t1 ON g.team1 = t1.teamID JOIN teams t2 ON g.team2 = t2.teamID"
    ).fetchall() if is_scorekeeper else []

    return render_template("account.html", fname=fname, user_data = user_data, is_admin = is_admin, is_scorekeeper = is_scorekeeper, games = games)

@bp.route("/update_score", methods = ["POST"])
def update_score():
    game_id = request.form.get("game_id")

    team1_score = request.form.get("team1_score")
    team2_score = request.form.get("team2_score")

    get_db().execute(
        "UPDATE games SET score1 = ?, score2 = ? WHERE gameID = ?",
        (team1_score, team2_score, game_id,),
    )

    get_db().commit()

    return redirect("/account")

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
    bracket = make_tournament(seeds)
    
    return render_template("tournament.html", seeds=seeds, bracket=bracket)

@bp.route("/schedule")
def schedule():
    matches = get_db().execute(
            #SQL statement to get team names, scores, and winning team
            "SELECT t1.teamName AS team1, t2.teamName AS team2, g.date, g.score1, g.score2, tw.teamName AS winningTeam FROM games g JOIN teams t1 ON g.team1 = t1.teamID JOIN teams t2 ON g.team2 = t2.teamID LEFT JOIN teams tw ON g.winningTeam = tw.teamID ORDER BY g.date, g.gameID;"
        ).fetchall()
    
    return render_template("schedule.html", matches=[dict(m) for m in matches])