from db import db

def create_tables():
    with db() as conn:
        c = conn.cursor()
        c.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            code      TEXT NOT NULL UNIQUE,
            title     TEXT NOT NULL,
            is_active INTEGER NOT NULL DEFAULT 1
        )""")
        c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            tg_id             INTEGER PRIMARY KEY,
            username          TEXT,
            first_name        TEXT,
            last_name         TEXT,
            active_product_id INTEGER,
            created_at        TEXT NOT NULL,
            updated_at        TEXT NOT NULL,
            FOREIGN KEY (active_product_id) REFERENCES products(id) ON DELETE SET NULL
        )""")
        c.execute("""
        CREATE TABLE IF NOT EXISTS user_products (
            user_id      INTEGER NOT NULL,
            product_id   INTEGER NOT NULL,
            activated_at TEXT NOT NULL,
            PRIMARY KEY (user_id, product_id),
            FOREIGN KEY (user_id)    REFERENCES users(tg_id)  ON DELETE CASCADE,
            FOREIGN KEY (product_id) REFERENCES products(id)  ON DELETE CASCADE
        )""")
        c.execute("CREATE INDEX IF NOT EXISTS idx_user_products_user ON user_products(user_id)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_user_products_prod ON user_products(product_id)")