
PRAGMA foreign_keys = OFF;

-- Remove existing tables
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS games;
DROP TABLE IF EXISTS players;
DROP TABLE IF EXISTS teams;

PRAGMA foreign_keys = ON;

-- =====================================
-- CREATE TABLES
-- =====================================

CREATE TABLE teams (
    teamCaptain INTEGER REFERENCES players(playerID),
    teamName TEXT,
    teamID INTEGER PRIMARY KEY,
    FAA INTEGER CHECK (FAA IN (0, 1))
);

CREATE TABLE players (
    playerID INTEGER PRIMARY KEY,
    firstName TEXT,
    lastName TEXT,
    teamID INTEGER REFERENCES teams(teamID),
    LFT INTEGER CHECK (LFT IN (0, 1))
);

CREATE TABLE games (
    gameID INTEGER PRIMARY KEY,
    team1 INTEGER NOT NULL REFERENCES teams(teamID),
    team2 INTEGER NOT NULL REFERENCES teams(teamID),
    date TEXT NOT NULL,
    score1 INTEGER CHECK (score1 >= 0),
    score2 INTEGER CHECK (score2 >= 0),
    winningTeam INTEGER REFERENCES teams(teamID),
    CHECK (team1 != team2),
    CHECK (winningTeam = team1 OR winningTeam = team2)
);

CREATE TABLE users (
    userID INTEGER PRIMARY KEY AUTOINCREMENT,
    playerID INTEGER REFERENCES players(playerID),
    email TEXT NOT NULL UNIQUE,
    passwordHash TEXT NOT NULL,
    accountType TEXT NOT NULL
        CHECK (accountType IN ('player', 'scorekeeper', 'admin'))
);

-- =====================================
-- INSERT DUMMY TEAMS
-- =====================================

INSERT INTO teams (teamID, teamName, FAA, teamCaptain)
VALUES
    (1, 'Sharks', 0, NULL),
    (2, 'Wolves', 0, NULL),
    (3, 'Eagles', 0, NULL),
    (4, 'Bears', 0, NULL),
    (5, 'Free Agents', 1, NULL);

-- =====================================
-- INSERT DUMMY PLAYERS
-- =====================================

INSERT INTO players (playerID, firstName, lastName, teamID, LFT)
VALUES
    (1, 'John', 'Smith', 1, 0),
    (2, 'Michael', 'Johnson', 1, 0),
    (3, 'David', 'Williams', 1, 0),
    (4, 'James', 'Brown', 1, 0),

    (5, 'Ryan', 'Jones', 2, 0),
    (6, 'Daniel', 'Miller', 2, 0),
    (7, 'Matthew', 'Davis', 2, 0),
    (8, 'Andrew', 'Wilson', 2, 0),

    (9, 'Joshua', 'Anderson', 3, 0),
    (10, 'Ethan', 'Thomas', 3, 0),
    (11, 'Jacob', 'Moore', 3, 0),
    (12, 'Tyler', 'Jackson', 3, 0),

    (13, 'Alex', 'Martin', 4, 0),
    (14, 'Nathan', 'Lee', 4, 0),
    (15, 'Brandon', 'White', 4, 0),
    (16, 'Justin', 'Harris', 4, 0),

    (17, 'Connor', 'Clark', 5, 1),
    (18, 'Lucas', 'Lewis', 5, 1),
    (19, 'Noah', 'Walker', NULL, 1),
    (20, 'Jack', 'Hall', NULL, 1);

-- =====================================
-- ASSIGN TEAM CAPTAINS
-- =====================================

UPDATE teams SET teamCaptain = 1 WHERE teamID = 1;
UPDATE teams SET teamCaptain = 5 WHERE teamID = 2;
UPDATE teams SET teamCaptain = 9 WHERE teamID = 3;
UPDATE teams SET teamCaptain = 13 WHERE teamID = 4;
UPDATE teams SET teamCaptain = 17 WHERE teamID = 5;

-- =====================================
-- INSERT DUMMY GAMES
-- =====================================

INSERT INTO games
    (gameID, team1, team2, date, score1, score2, winningTeam)
VALUES
    (1, 1, 2, '2026-11-10', 5, 3, 1),
    (2, 3, 4, '2026-11-10', 2, 4, 4),
    (3, 1, 3, '2026-11-12', 1, 3, 3),
    (4, 2, 4, '2026-11-12', 6, 2, 2),
    (5, 1, 4, '2026-11-15', 4, 2, 1),
    (6, 2, 3, '2026-11-15', 3, 3, NULL),
    (7, 1, 5, '2026-11-18', 7, 1, 1),
    (8, 4, 5, '2026-11-20', 2, 3, 5),

    (9, 1, 2, '2026-12-10', NULL, NULL, NULL),
    (10, 3, 4, '2026-12-10', NULL, NULL, NULL),
    (11, 2, 5, '2026-12-12', NULL, NULL, NULL),
    (12, 1, 3, '2026-12-15', NULL, NULL, NULL);

-- =====================================
-- INSERT DUMMY USERS
-- =====================================

INSERT INTO users (playerID, email, passwordHash, accountType)
VALUES
    (1, 'john@example.com', 'dummyhash001', 'player'),
    (2, 'michael@example.com', 'dummyhash002', 'player'),
    (3, 'david@example.com', 'dummyhash003', 'player'),
    (5, 'ryan@example.com', 'dummyhash004', 'player'),
    (9, 'joshua@example.com', 'dummyhash005', 'player'),
    (13, 'alex@example.com', 'dummyhash006', 'player'),
    (17, 'connor@example.com', 'dummyhash007', 'player'),
    (19, 'noah@example.com', 'dummyhash008', 'player'),

    (NULL, 'scorekeeper1@example.com', 'dummyhash009', 'scorekeeper'),
    (NULL, 'scorekeeper2@example.com', 'dummyhash010', 'scorekeeper'),

    (NULL, 'admin1@example.com', 'dummyhash011', 'admin'),
    (NULL, 'admin2@example.com', 'dummyhash012', 'admin');

-- =====================================
-- VERIFY DATABASE
-- =====================================

SELECT * FROM teams;
SELECT * FROM players;
SELECT * FROM games;
SELECT * FROM users;

PRAGMA foreign_key_check;

