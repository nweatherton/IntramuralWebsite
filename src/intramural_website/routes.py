from flask import Blueprint, render_template, request
from .db import get_db #this is here to test db works

bp = Blueprint("main", __name__)

@bp.route("/")
def index():
    return render_template("index.html")

@bp.route("/login")
def login():
    return render_template("login.html")

@bp.route("/tournament")
def tournament():
    # matches = get_db().execute(
    #     "SELECT * FROM games"
    # ).fetchall()
    # delete later
    matches = [{"gameId": 1, "team1": 101, "team2": 102, "winningTeam": 101},
        {"gameId": 2, "team1": 103, "team2": 104, "winningTeam": 104},
        {"gameId": 3, "team1": 105, "team2": 106, "winningTeam": 105},
        {"gameId": 4, "team1": 107, "team2": 108, "winningTeam": 108},
        {"gameId": 5, "team1": 101, "team2": 104, "winningTeam": 104},
        {"gameId": 6, "team1": 105, "team2": 108, "winningTeam": 105},
        {"gameId": 7, "team1": 104, "team2": 105, "winningTeam": None}]
    return render_template("tournament.html", matches=[dict(m) for m in matches])

@bp.route("/schedule")
def schedule():
    return render_template("schedule.html")

@bp.route("/testdata")
def testdata():
    rows = get_db().execute(
        "SELECT * FROM test_table"
    ).fetchall()
    return {"test data": [dict(r) for r in rows]}