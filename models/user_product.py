from dataclasses import dataclass
import sqlite3
from typing import Optional, List, Dict, Any
from db import db, now_iso

@dataclass
class UserProduct:
    user_id: int  # tg_id
    product_id: int
    activated_at: Optional[str] = None

    @staticmethod
    def from_row(row: sqlite3.Row) -> "UserProduct":
        return UserProduct(user_id=row["user_id"], product_id=row["product_id"], activated_at=row["activated_at"])

    @classmethod
    def add(cls, user_id: int, product_id: int) -> None:
        ts = now_iso()
        with db() as conn:
            conn.execute("""
                INSERT OR IGNORE INTO user_products(user_id, product_id, activated_at)
                VALUES (?, ?, ?)
            """, (user_id, product_id, ts))

    @classmethod
    def owns(cls, user_id: int, product_id: int) -> bool:
        with db() as conn:
            row = conn.execute("""
                SELECT 1 FROM user_products WHERE user_id=? AND product_id=?""",
                (user_id, product_id)).fetchone()
            return bool(row)

    @classmethod
    def count_for_user(cls, user_id: int) -> int:
        with db() as conn:
            return conn.execute("SELECT COUNT(*) FROM user_products WHERE user_id=?", (user_id,)).fetchone()[0]
    
    @classmethod
    def list_for_user(cls, user_id: int) -> List[Dict[str, Any]]:
        with db() as conn:
            rows = conn.execute("""
                SELECT * FROM user_products WHERE user_id=?
            """, (user_id,)).fetchall()
            return [dict(r) for r in rows]