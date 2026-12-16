
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "recalldesk_history.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def initialize_history_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id TEXT NOT NULL,
                customer_message TEXT NOT NULL,
                assistant_response TEXT NOT NULL,
                risk_level TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


def save_interaction(customer_id, customer_message,
                     assistant_response, risk_level):
    initialize_history_db()

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO interactions (
                customer_id,
                customer_message,
                assistant_response,
                risk_level,
                created_at
            ) VALUES (?, ?, ?, ?, ?)
        """, (
            customer_id,
            customer_message,
            assistant_response,
            risk_level,
            datetime.now(timezone.utc).isoformat()
        ))


def get_customer_history(customer_id, limit=50):
    initialize_history_db()

    with get_connection() as conn:
        cursor = conn.execute("""
            SELECT customer_message, assistant_response,
                   risk_level, created_at
            FROM interactions
            WHERE customer_id = ?
            ORDER BY id DESC
            LIMIT ?
        """, (customer_id, limit))

        return cursor.fetchall()
