"""Bot memory in one SQLite file. Only human decisions turn text into something the bot reuses."""
import pathlib
import sqlite3

DB_FILE = pathlib.Path(__file__).parent / "memory.db"
HISTORY = 6  # last approved exchanges with the same author

SCHEMA = """
CREATE TABLE IF NOT EXISTS exchanges(
    id INTEGER PRIMARY KEY, time TEXT DEFAULT CURRENT_TIMESTAMP,
    author TEXT NOT NULL, message TEXT NOT NULL, draft TEXT, final TEXT,
    decision TEXT NOT NULL CHECK (decision IN ('approved','edited','rejected','blocked')),
    reason TEXT);
"""
GOOD = "decision IN ('approved','edited')"


def connect(path=DB_FILE):
    db = sqlite3.connect(path)
    db.execute("PRAGMA secure_delete = ON")  # "forget" must really erase
    db.executescript(SCHEMA)
    return db


def remember(db, author, message, decision, draft=None, final=None, reason=None):
    with db:
        db.execute(
            "INSERT INTO exchanges(author, message, decision, draft, final, reason) VALUES (?,?,?,?,?,?)",
            (author, message, decision, draft, final, reason),
        )


def history(db, author):
    """Oldest first."""
    rows = db.execute(
        f"SELECT message, final FROM exchanges WHERE author = ? AND {GOOD} ORDER BY id DESC LIMIT ?",
        (author, HISTORY),
    ).fetchall()
    return rows[::-1]
