"""SQLite storage: users, test results, roadmap progress and daily activity (for streaks)."""
import json
import sqlite3
from datetime import date, datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "pathfinder.db"


def _connect():
    return sqlite3.connect(DB_PATH)


def init_db():
    with _connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            display_name TEXT NOT NULL,
            stream TEXT,
            salt TEXT NOT NULL,
            pw_hash TEXT NOT NULL,
            created_at TEXT NOT NULL)""")
        cols = [r[1] for r in con.execute("PRAGMA table_info(users)")]
        if "college" not in cols:  # added in v3
            con.execute("ALTER TABLE users ADD COLUMN college TEXT")
        con.execute("""CREATE TABLE IF NOT EXISTS goals (
            username TEXT PRIMARY KEY,
            text TEXT NOT NULL,
            domain TEXT,
            target_date TEXT NOT NULL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            scores TEXT NOT NULL,
            created_at TEXT NOT NULL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS progress (
            username TEXT NOT NULL,
            domain TEXT NOT NULL,
            step INTEGER NOT NULL,
            done INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (username, domain, step))""")
        con.execute("""CREATE TABLE IF NOT EXISTS activity (
            username TEXT NOT NULL,
            day TEXT NOT NULL,
            kind TEXT NOT NULL,
            count INTEGER NOT NULL DEFAULT 1,
            PRIMARY KEY (username, day, kind))""")


# ---------- users ----------
def create_user(username, display_name, stream, salt, pw_hash, college=None):
    with _connect() as con:
        con.execute("""INSERT INTO users (username, display_name, stream, salt, pw_hash, created_at, college)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (username, display_name, stream, salt, pw_hash,
                     datetime.now().isoformat(timespec="seconds"), college))


def all_users():
    with _connect() as con:
        con.row_factory = sqlite3.Row
        rows = con.execute("SELECT username, display_name, stream, college, created_at FROM users").fetchall()
    return [dict(r) for r in rows]


def get_user(username):
    with _connect() as con:
        con.row_factory = sqlite3.Row
        row = con.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    return dict(row) if row else None


# ---------- results ----------
def save_result(username, results):
    with _connect() as con:
        con.execute("INSERT INTO results (username, scores, created_at) VALUES (?, ?, ?)",
                    (username, json.dumps(results), datetime.now().isoformat(timespec="seconds")))


def latest_result(username):
    with _connect() as con:
        row = con.execute("SELECT scores FROM results WHERE username = ? ORDER BY id DESC LIMIT 1",
                          (username,)).fetchone()
    return json.loads(row[0]) if row else None


def result_history(username):
    """All past results, oldest first: list of (created_at, scores dict)."""
    with _connect() as con:
        rows = con.execute("SELECT created_at, scores FROM results WHERE username = ? ORDER BY id",
                           (username,)).fetchall()
    return [(c, json.loads(s)) for c, s in rows]


def count_results(username):
    with _connect() as con:
        return con.execute("SELECT COUNT(*) FROM results WHERE username = ?", (username,)).fetchone()[0]


# ---------- roadmap progress ----------
def set_step(username, domain, step, done):
    with _connect() as con:
        con.execute("""INSERT INTO progress (username, domain, step, done) VALUES (?, ?, ?, ?)
                       ON CONFLICT(username, domain, step) DO UPDATE SET done = excluded.done""",
                    (username, domain, step, int(done)))


def done_steps(username, domain):
    with _connect() as con:
        rows = con.execute("SELECT step FROM progress WHERE username = ? AND domain = ? AND done = 1",
                           (username, domain)).fetchall()
    return {r[0] for r in rows}


def all_done_steps(username):
    """Returns {domain: set(step indexes)} for every domain with progress."""
    with _connect() as con:
        rows = con.execute("SELECT domain, step FROM progress WHERE username = ? AND done = 1",
                           (username,)).fetchall()
    out = {}
    for d, s in rows:
        out.setdefault(d, set()).add(s)
    return out


# ---------- activity (streaks) ----------
def log_activity(username, kind, day=None):
    day = (day or date.today()).isoformat()
    with _connect() as con:
        con.execute("""INSERT INTO activity (username, day, kind) VALUES (?, ?, ?)
                       ON CONFLICT(username, day, kind) DO UPDATE SET count = count + 1""",
                    (username, day, kind))


def active_days(username):
    with _connect() as con:
        rows = con.execute("SELECT DISTINCT day FROM activity WHERE username = ?", (username,)).fetchall()
    return {date.fromisoformat(r[0]) for r in rows}


def activity_by_day(username):
    """{date: number of things done that day}, for the activity calendar."""
    with _connect() as con:
        rows = con.execute("SELECT day, SUM(count) FROM activity WHERE username = ? GROUP BY day",
                           (username,)).fetchall()
    return {date.fromisoformat(d): n for d, n in rows}


def activity_total(username, kind):
    with _connect() as con:
        row = con.execute("SELECT COALESCE(SUM(count), 0) FROM activity WHERE username = ? AND kind = ?",
                          (username, kind)).fetchone()
    return row[0]


# ---------- goals ----------
def set_goal(username, text, domain, target_date):
    with _connect() as con:
        con.execute("""INSERT INTO goals VALUES (?, ?, ?, ?)
                       ON CONFLICT(username) DO UPDATE SET text = excluded.text, domain = excluded.domain,
                       target_date = excluded.target_date""",
                    (username, text, domain, target_date.isoformat()))


def get_goal(username):
    with _connect() as con:
        row = con.execute("SELECT text, domain, target_date FROM goals WHERE username = ?", (username,)).fetchone()
    return {"text": row[0], "domain": row[1], "target_date": date.fromisoformat(row[2])} if row else None


def clear_goal(username):
    with _connect() as con:
        con.execute("DELETE FROM goals WHERE username = ?", (username,))
