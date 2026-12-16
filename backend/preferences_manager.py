
import re
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "recalldesk_history.db"
)


def initialize_preferences_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS customer_preferences (
                customer_id TEXT NOT NULL,
                preference_key TEXT NOT NULL,
                preference_value TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                PRIMARY KEY (customer_id, preference_key)
            )
        """)


def update_support_preference(customer_id, message):
    initialize_preferences_db()

    text = message.lower()

    has_update_intent = bool(re.search(
        r"\b(prefer|switch|change|update|updated|instead|rather)\b",
        text
    ))

    if not has_update_intent:
        return None

    if re.search(r"\b(phone|call)\b", text):
        preference = "phone"
    elif re.search(r"\b(email|e-mail)\b", text):
        preference = "email"
    else:
        return None

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT INTO customer_preferences (
                customer_id,
                preference_key,
                preference_value,
                updated_at
            )
            VALUES (?, 'support_method', ?, ?)
            ON CONFLICT(customer_id, preference_key)
            DO UPDATE SET
                preference_value = excluded.preference_value,
                updated_at = excluded.updated_at
        """, (
            customer_id,
            preference,
            datetime.now(timezone.utc).isoformat()
        ))

    return preference


def get_support_preference(customer_id):
    initialize_preferences_db()

    with sqlite3.connect(DB_PATH) as conn:
        result = conn.execute("""
            SELECT preference_value
            FROM customer_preferences
            WHERE customer_id = ?
            AND preference_key = 'support_method'
        """, (customer_id,)).fetchone()

    return result[0] if result else None
