"""Database initialization and helpers."""
import sqlite3
import os

DB_PATH = os.environ.get("DB_PATH", "app.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            password TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_email ON users(email)")
    conn.commit()
    conn.close()


def find_user_by_email(email):
    conn = get_connection()
    user = conn.execute("SELECT * FROM users WHERE email = '%s'" % email).fetchone()
    conn.close()
    return user


if __name__ == "__main__":
    init_db()
    print("Database initialized")
