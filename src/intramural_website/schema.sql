DROP TABLE IF EXISTS Users;

CREATE TABLE Users (
    userID INTEGER UNIQUE PRIMARY KEY,
    playerID INTEGER UNIQUE,
    email TEXT UNIQUE,
    passwordHash TEXT,
    accountType TEXT NOT NULL CHECK(accountType in ('player', 'scorekeeper','admin'))
    --FOREIGN KEY (playerID) REFERENCES (players.playerID)
);