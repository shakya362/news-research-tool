"""SQLite storage for saved searches and historical research snapshots."""
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[2] / "research_history.db"


def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS saved_searches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS research_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query TEXT NOT NULL,
                from_date TEXT,
                to_date TEXT,
                created_at TEXT NOT NULL,
                articles_json TEXT NOT NULL,
                summary TEXT DEFAULT '',
                sentiment_json TEXT DEFAULT '[]'
            )
        """)


def save_search(query):
    init_db()
    with _connect() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO saved_searches(query, created_at) VALUES (?, ?)",
            (query.strip(), datetime.now(timezone.utc).isoformat()),
        )


def list_saved_searches():
    init_db()
    with _connect() as conn:
        return [dict(row) for row in conn.execute(
            "SELECT id, query, created_at FROM saved_searches ORDER BY created_at DESC"
        ).fetchall()]


def delete_saved_search(search_id):
    init_db()
    with _connect() as conn:
        conn.execute("DELETE FROM saved_searches WHERE id = ?", (int(search_id),))


def save_research_run(query, from_date, to_date, articles, summary="", sentiment=None):
    init_db()
    with _connect() as conn:
        conn.execute(
            """INSERT INTO research_runs
            (query, from_date, to_date, created_at, articles_json, summary, sentiment_json)
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                query,
                str(from_date) if from_date else "",
                str(to_date) if to_date else "",
                datetime.now(timezone.utc).isoformat(),
                json.dumps(articles, ensure_ascii=False),
                summary or "",
                json.dumps(sentiment or [], ensure_ascii=False),
            ),
        )


def list_research_runs(limit=100):
    init_db()
    with _connect() as conn:
        rows = conn.execute(
            """SELECT id, query, from_date, to_date, created_at, articles_json,
                      summary, sentiment_json
               FROM research_runs ORDER BY created_at DESC LIMIT ?""",
            (int(limit),),
        ).fetchall()
    result = []
    for row in rows:
        item = dict(row)
        item["articles"] = json.loads(item.pop("articles_json") or "[]")
        item["sentiment"] = json.loads(item.pop("sentiment_json") or "[]")
        result.append(item)
    return result
