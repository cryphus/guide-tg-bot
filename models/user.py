from dataclasses import dataclass
import sqlite3
from typing import Optional, List, Dict, Any
from db import db, now_iso
from models.user_product import UserProduct

@dataclass
class User:
    tg_id: int
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    active_product_id: Optional[int] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None

    @staticmethod
    def from_row(row: sqlite3.Row) -> "User":
        return User(
            tg_id=row["tg_id"],
            username=row["username"],
            first_name=row["first_name"],
            last_name=row["last_name"],
            active_product_id=row["active_product_id"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def save(self) -> None:
        ts = now_iso()
        self.created_at = self.created_at or ts
        self.updated_at = ts
        with db() as conn:
            conn.execute("""
                INSERT INTO users (tg_id, username, first_name, last_name, active_product_id, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(tg_id) DO UPDATE SET
                  username=excluded.username,
                  first_name=excluded.first_name,
                  last_name=excluded.last_name,
                  active_product_id=COALESCE(excluded.active_product_id, users.active_product_id),
                  updated_at=excluded.updated_at
            """, (self.tg_id, self.username, self.first_name, self.last_name,
                  self.active_product_id, self.created_at, self.updated_at))

    @classmethod
    def get(cls, tg_id: int) -> Optional["User"]:
        with db() as conn:
            row = conn.execute("SELECT * FROM users WHERE tg_id=?", (tg_id,)).fetchone()
            return cls.from_row(row) if row else None

    def set_active_product(self, product_id: int) -> bool:
        if not UserProduct.owns(self.tg_id, product_id):
            return False
        ts = now_iso()
        with db() as conn:
            conn.execute("UPDATE users SET active_product_id=?, updated_at=? WHERE tg_id=?",
                         (product_id, ts, self.tg_id))
        self.active_product_id = product_id
        self.updated_at = ts
        return True

    def list_products(self) -> List[Dict[str, Any]]:
        with db() as conn:
            rows = conn.execute("""
                SELECT p.id, p.code, p.title,
                       CASE WHEN p.id = u.active_product_id THEN 1 ELSE 0 END AS is_active,
                       up.activated_at
                FROM user_products up
                JOIN products p ON p.id = up.product_id
                JOIN users u     ON u.tg_id = up.user_id
                WHERE up.user_id = ?
                ORDER BY up.activated_at
            """, (self.tg_id,)).fetchall()
            return [dict(r) for r in rows]

    def get_device_titles(self) -> list[str]:
        """
        Возвращает список названий всех устройств пользователя.
        """
        with db() as conn:
            rows = conn.execute("""
                SELECT p.title
                FROM user_products up
                JOIN products p ON p.id = up.product_id
                WHERE up.user_id = ?
                ORDER BY up.activated_at
            """, (self.tg_id,)).fetchall()
            return [row["title"] for row in rows]