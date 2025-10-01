import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Iterable

DB_PATH = "bot.db"

def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()

@contextmanager
def db() -> Iterable[sqlite3.Connection]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()
