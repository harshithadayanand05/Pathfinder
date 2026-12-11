"""Saves results and roadmap progress in a small SQLite database (pathfinder.db)."""
import json
import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "pathfinder.db"


def _connect():
    return sqlite3.connect(DB_PATH)


def init_db():
    with _connect() as con:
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


def save_result(username, results):
    with _connect() as con:
        con.execute("INSERT INTO results (username, scores, created_at) VALUES (?, ?, ?)",
                    (username, json.dumps(results), datetime.now().isoformat(timespec="seconds")))


def latest_result(username):
    with _connect() as con:
        row = con.execute("SELECT scores FROM results WHERE username = ? ORDER BY id DESC LIMIT 1",
                          (username,)).fetchone()
    return json.loads(row[0]) if row else None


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
