-- Database schema for the Gaming Social Platform.
-- NOTE: Gaming.py loads this file on start-up, but it was missing from the repo.
-- This version matches the table and column names used in Gaming.py and the
-- group's relational design. Check with Providence/Ubay before relying on it.
-- Added by Osama Khalik (25166677); generated with Claude (Anthropic), 20 Dec 2026.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS Users (
    User_ID   INTEGER PRIMARY KEY AUTOINCREMENT,
    Username  TEXT NOT NULL UNIQUE,
    Email     TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS Games (
    Game_ID     INTEGER PRIMARY KEY AUTOINCREMENT,
    Title       TEXT NOT NULL,
    Description TEXT
);

CREATE TABLE IF NOT EXISTS Discussions (
    Discussion_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    User_ID       INTEGER NOT NULL REFERENCES Users(User_ID) ON DELETE CASCADE,
    Game_ID       INTEGER NOT NULL REFERENCES Games(Game_ID) ON DELETE CASCADE,
    Discussion_Text TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS Reviews (
    Review_ID    INTEGER PRIMARY KEY AUTOINCREMENT,
    User_ID      INTEGER NOT NULL REFERENCES Users(User_ID) ON DELETE CASCADE,
    Game_ID      INTEGER NOT NULL REFERENCES Games(Game_ID) ON DELETE CASCADE,
    Rating_Value INTEGER NOT NULL CHECK (Rating_Value BETWEEN 1 AND 5)
);

CREATE TABLE IF NOT EXISTS User_Generated_Content (
    Content_ID   INTEGER PRIMARY KEY AUTOINCREMENT,
    User_ID      INTEGER NOT NULL REFERENCES Users(User_ID) ON DELETE CASCADE,
    Game_ID      INTEGER NOT NULL REFERENCES Games(Game_ID) ON DELETE CASCADE,
    Content_Type TEXT,
    File_URL     TEXT NOT NULL
);

-- One-way "follow": a row (1, 2) means user 1 follows user 2.
-- The composite primary key stops the same follow being stored twice,
-- and the CHECK stops a user following themselves.
CREATE TABLE IF NOT EXISTS User_Friendships (
    User_ID   INTEGER NOT NULL REFERENCES Users(User_ID) ON DELETE CASCADE,
    Friend_ID INTEGER NOT NULL REFERENCES Users(User_ID) ON DELETE CASCADE,
    PRIMARY KEY (User_ID, Friend_ID),
    CHECK (User_ID <> Friend_ID)
);

CREATE TABLE IF NOT EXISTS Achievements (
    Achievement_ID   INTEGER PRIMARY KEY AUTOINCREMENT,
    Achievement_Name TEXT NOT NULL,
    Description      TEXT
);

CREATE TABLE IF NOT EXISTS User_Achievements (
    User_ID        INTEGER NOT NULL REFERENCES Users(User_ID) ON DELETE CASCADE,
    Achievement_ID INTEGER NOT NULL REFERENCES Achievements(Achievement_ID) ON DELETE CASCADE,
    PRIMARY KEY (User_ID, Achievement_ID)
);
