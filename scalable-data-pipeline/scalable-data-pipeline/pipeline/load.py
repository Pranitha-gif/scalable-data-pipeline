"""Load: idempotent batch upserts into SQLite."""
import sqlite3
from typing import List, Tuple

SCHEMA = """
CREATE TABLE IF NOT EXISTS transactions (
    id     INTEGER PRIMARY KEY,
    name   TEXT NOT NULL,
    amount REAL NOT NULL,
    date   TEXT NOT NULL
);
"""


def connect(db_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute(SCHEMA)
    return conn


def upsert(conn: sqlite3.Connection, rows: List[Tuple]) -> int:
    conn.executemany(
        """INSERT INTO transactions (id, name, amount, date) VALUES (?, ?, ?, ?)
           ON CONFLICT(id) DO UPDATE SET
             name=excluded.name, amount=excluded.amount, date=excluded.date""",
        rows,
    )
    conn.commit()
    return len(rows)
