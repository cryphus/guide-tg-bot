from dataclasses import dataclass
import sqlite3
from typing import Optional
from db import db

@dataclass
class Product:
    id: Optional[int]
    code: str
    title: str
    is_active: int = 1

    @staticmethod
    def from_row(row: sqlite3.Row) -> "Product":
        return Product(id=row["id"], code=row["code"], title=row["title"], is_active=row["is_active"])

    @classmethod
    def get_by_code(cls, code: str) -> Optional["Product"]:
        with db() as conn:
            row = conn.execute("SELECT * FROM products WHERE code=?", (code,)).fetchone()
            return cls.from_row(row) if row else None

    @classmethod
    def exists(cls, code: str) -> bool:
        with db() as conn:
            row = conn.execute("SELECT 1 FROM products WHERE code=?", (code,)).fetchone()
            return bool(row)

    @classmethod
    def ensure(cls, code: str, title: Optional[str] = None) -> "Product":
        prod = cls.get_by_code(code)
        if prod:
            return prod
        with db() as conn:
            if not title:
                title = code
            cur = conn.execute("INSERT INTO products(code, title) VALUES(?, ?)", (code, title))
            pid = cur.lastrowid
            row = conn.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
            return cls.from_row(row)
