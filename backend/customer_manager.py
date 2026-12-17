import re
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "recalldesk_history.db"

SAMPLE_CUSTOMERS = {
    "demo-customer-001": {
        "name": "Alex Morgan",
        "segment": "Returning customer"
    },
    "demo-customer-002": {
        "name": "Jamie Taylor",
        "segment": "New customer"
    }
}


def initialize_customer_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                segment TEXT NOT NULL DEFAULT 'New customer',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)


def get_sample_customers():
    initialize_customer_db()
    customers = dict(SAMPLE_CUSTOMERS)

    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            "SELECT customer_id, name, segment FROM customers ORDER BY name"
        ).fetchall()

    for customer_id, name, segment in rows:
        customers[customer_id] = {
            "name": name,
            "segment": segment
        }

    return customers


def validate_customer_id(customer_id):
    return bool(
        customer_id and
        re.fullmatch(r"[A-Za-z0-9_-]{3,64}", customer_id)
    )


def add_customer(customer_id, name, email="", phone="", segment="New customer"):
    initialize_customer_db()

    customer_id = customer_id.strip()
    name = name.strip()
    email = email.strip()
    phone = phone.strip()

    if not validate_customer_id(customer_id):
        return False, "Customer ID must be 3–64 letters, numbers, hyphens or underscores."

    if not name:
        return False, "Customer name is required."

    if email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return False, "Enter a valid email address."

    try:
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute("""
                INSERT INTO customers
                (customer_id, name, email, phone, segment)
                VALUES (?, ?, ?, ?, ?)
            """, (customer_id, name, email, phone, segment))
        return True, "Customer added successfully."

    except sqlite3.IntegrityError:
        return False, "This customer ID already exists."
