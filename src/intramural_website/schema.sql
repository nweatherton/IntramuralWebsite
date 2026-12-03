DROP Table if exists players; 
CREATE TABLE players (
    playerID INTEGER PRIMARY KEY,
    firstName TEXT,
    lastName TEXT,
    teamID INTEGER REFERENCES teams(teamID),
    LFT INTEGER CHECK (LFT IN (0, 1))
);

DROP Table if exists teams; 
CREATE TABLE teams (
    teamCaptain INTEGER REFERENCES players(playerID),
    teamName TEXT,
    teamID INTEGER PRIMARY KEY,
    FAA INTEGER CHECK (FAA IN (0, 1))
);

DROP table if exists games; 
Create TABLE games (
	gameID integer PRIMARY KEY,
	team1 INTEGER not Null references teams(teamID), 
	team2 INTEGER not Null REFERENCES teams(teamID), 
	date Text not null, 
	score1 INTEGER CHECK (score1 >= 0), 
	score2 INTEGER CHECK (score2 >= 0), 
	winningTeam INTEGER REFERENCES teams(teamID), 
	CHECK (team1 != team2), 
	CHECK (winningTeam = team1 or winningTeam = team2)
); 

DROP table if exists users;
CREATE TABLE users (
    userID INTEGER PRIMARY KEY AUTOINCREMENT,
    playerID INTEGER REFERENCES players(playerID),
    email TEXT NOT NULL UNIQUE,
    passwordHash TEXT NOT NULL,
    accountType TEXT NOT NULL
    CHECK (accountType IN ('player', 'scorekeeper', 'admin'))
);
	

