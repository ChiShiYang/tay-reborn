"""Bot memory in one SQLite file. Only human decisions turn text into something the bot reuses."""
import pathlib
import re
import sqlite3

DB_FILE = pathlib.Path(__file__).parent / "memory.db"
HISTORY = 6  # last approved exchanges with the same author
EXAMPLES = 4  # similar approved exchanges with anyone
LESSONS = 30  # newest operator rules

SCHEMA = """
CREATE TABLE IF NOT EXISTS exchanges(
    id INTEGER PRIMARY KEY, time TEXT DEFAULT CURRENT_TIMESTAMP,
    author TEXT NOT NULL, message TEXT NOT NULL, draft TEXT, final TEXT,
    decision TEXT NOT NULL CHECK (decision IN ('approved','edited','rejected','blocked')),
    reason TEXT);
CREATE TABLE IF NOT EXISTS lessons(id INTEGER PRIMARY KEY, text TEXT NOT NULL UNIQUE);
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


def _stems(text):
    return {word[:5] for word in re.findall(r"\w+", text.lower()) if len(word) > 3}


def examples(db, author, message):
    """Similar exchanges with other authors, operator-edited ones first among equals."""
    # ponytail: word-prefix overlap over a full scan; switch to embeddings past a few thousand rows
    wanted = _stems(message)
    rows = db.execute(
        f"SELECT id, message, final, decision = 'edited' FROM exchanges WHERE author != ? AND {GOOD}",
        (author,),
    )
    scored = [(len(wanted & _stems(m)), edited, i, m, f) for i, m, f, edited in rows]
    best = sorted((s for s in scored if s[0]), reverse=True)[:EXAMPLES]
    return [{"message": m, "reply": f} for *_, m, f in best]


def learn(db, text):
    with db:
        db.execute("INSERT OR IGNORE INTO lessons(text) VALUES (?)", (text,))


def lessons(db):
    """(id, text), oldest first."""
    return db.execute("SELECT id, text FROM lessons ORDER BY id DESC LIMIT ?", (LESSONS,)).fetchall()[::-1]


def unlearn(db, lesson_id):
    with db:
        return db.execute("DELETE FROM lessons WHERE id = ?", (lesson_id,)).rowcount


def forget(db, author):
    with db:
        return db.execute("DELETE FROM exchanges WHERE author = ?", (author,)).rowcount
