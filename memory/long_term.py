import sqlite3
import json
from datetime import datetime
from pathlib import Path

DB_PATH = Path("memory/long_term.db")


def _conn():
    DB_PATH.parent.mkdir(exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.execute("""
        CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            goal TEXT,
            result TEXT,
            score REAL,
            created_at TEXT
        )
    """)
    con.commit()
    return con


def save(session_id: str, goal: str, result: dict, score: float):
    with _conn() as con:
        con.execute(
            "INSERT INTO memories (session_id, goal, result, score, created_at) VALUES (?,?,?,?,?)",
            (session_id, goal, json.dumps(result), score, datetime.utcnow().isoformat()),
        )


def search(query: str, limit: int = 5) -> list[dict]:
    with _conn() as con:
        rows = con.execute(
            "SELECT goal, result, score, created_at FROM memories WHERE goal LIKE ? ORDER BY score DESC LIMIT ?",
            (f"%{query}%", limit),
        ).fetchall()
    return [{"goal": r[0], "result": json.loads(r[1]), "score": r[2], "created_at": r[3]} for r in rows]


def get_all(limit: int = 20) -> list[dict]:
    with _conn() as con:
        rows = con.execute(
            "SELECT goal, result, score, created_at FROM memories ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [{"goal": r[0], "result": json.loads(r[1]), "score": r[2], "created_at": r[3]} for r in rows]
