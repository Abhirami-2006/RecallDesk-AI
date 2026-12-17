import os
import smtplib
from email.message import EmailMessage
import sqlite3
import hashlib
import secrets
import re
from pathlib import Path
from datetime import datetime, timedelta, timezone

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "recalldesk_auth.db"
MAX_ATTEMPTS = 5
LOCKOUT_MINUTES = 10


def initialize_auth_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS login_attempts (
                username TEXT PRIMARY KEY,
                attempts INTEGER NOT NULL DEFAULT 0,
                locked_until TEXT
            )
        """)


def admin_exists():
    initialize_auth_db()
    with sqlite3.connect(DB_PATH) as conn:
        return conn.execute("SELECT 1 FROM admins LIMIT 1").fetchone() is not None


def hash_password(password):
    salt = secrets.token_bytes(16)
    hashed = hashlib.scrypt(password.encode(), salt=salt, n=16384, r=8, p=1)
    return salt.hex() + "$" + hashed.hex()


def verify_password(password, stored_hash):
    try:
        salt_hex, hash_hex = stored_hash.split("$")
        hashed = hashlib.scrypt(
            password.encode(), salt=bytes.fromhex(salt_hex),
            n=16384, r=8, p=1
        )
        return secrets.compare_digest(hashed.hex(), hash_hex)
    except (ValueError, TypeError):
        return False


def create_admin(username, password):
    initialize_auth_db()
    username = username.strip().lower()

    if not re.fullmatch(r"[a-z0-9_.-]{3,32}", username):
        return False, "Username must be 3–32 valid characters."
    if len(password) < 12:
        return False, "Password must contain at least 12 characters."
    if len(password) > 256:
        return False, "Password is too long."

    with sqlite3.connect(DB_PATH) as conn:
        if conn.execute("SELECT 1 FROM admins LIMIT 1").fetchone():
            return False, "An administrator already exists."
        conn.execute(
            "INSERT INTO admins (username, password_hash, created_at) VALUES (?, ?, ?)",
            (username, hash_password(password), datetime.now(timezone.utc).isoformat())
        )
    return True, "Administrator account created."


def verify_login(username, password):
    initialize_auth_db()
    username = username.strip().lower()
    now = datetime.now(timezone.utc)

    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT attempts, locked_until FROM login_attempts WHERE username = ?",
            (username,)
        ).fetchone()

        if row and row[1]:
            if now < datetime.fromisoformat(row[1]):
                return False, "Too many attempts. Try again later."

        admin = conn.execute(
            "SELECT password_hash FROM admins WHERE username = ?",
            (username,)
        ).fetchone()

        if admin and verify_password(password, admin[0]):
            conn.execute("DELETE FROM login_attempts WHERE username = ?", (username,))
            return True, "Login successful."

        attempts = (row[0] if row else 0) + 1
        locked_until = (
            (now + timedelta(minutes=LOCKOUT_MINUTES)).isoformat()
            if attempts >= MAX_ATTEMPTS else None
        )

        conn.execute("""
            INSERT INTO login_attempts (username, attempts, locked_until)
            VALUES (?, ?, ?)
            ON CONFLICT(username) DO UPDATE SET
                attempts = excluded.attempts,
                locked_until = excluded.locked_until
        """, (username, attempts, locked_until))

    return False, "Invalid username or password."
def initialize_otp_db():
    initialize_auth_db()

    with sqlite3.connect(DB_PATH) as conn:
        columns = [
            row[1]
            for row in conn.execute(
                "PRAGMA table_info(admins)"
            ).fetchall()
        ]

        if "email" not in columns:
            conn.execute(
                "ALTER TABLE admins ADD COLUMN email TEXT"
            )

        conn.execute("""
            CREATE TABLE IF NOT EXISTS otp_verifications (
                username TEXT PRIMARY KEY,
                otp_hash TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                attempts INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
        """)


def set_admin_email(username, email):
    initialize_otp_db()

    username = username.strip().lower()
    email = email.strip().lower()

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return False, "Enter a valid email address."

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "UPDATE admins SET email = ? WHERE username = ?",
            (email, username)
        )

    return True, "Admin email saved."


def get_admin_email(username):
    initialize_otp_db()

    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT email FROM admins WHERE username = ?",
            (username.strip().lower(),)
        ).fetchone()

    return row[0] if row else None
def send_admin_otp(username):
    initialize_otp_db()

    username = username.strip().lower()
    email = get_admin_email(username)

    if not email:
        return False, "No admin email registered."

    smtp_email = os.getenv("SMTP_EMAIL")
    smtp_password = os.getenv("SMTP_APP_PASSWORD")

    if not smtp_email or not smtp_password:
        return False, "Email configuration is missing."

    now = datetime.now(timezone.utc)

    otp = f"{secrets.randbelow(1000000):06d}"
    otp_hash = hashlib.sha256(otp.encode()).hexdigest()
    expires = now + timedelta(minutes=5)

    with sqlite3.connect(DB_PATH) as conn:
        existing = conn.execute(
            "SELECT created_at FROM otp_verifications WHERE username = ?",
            (username,)
        ).fetchone()

        if existing:
            created = datetime.fromisoformat(existing[0])
            if now < created + timedelta(seconds=60):
                return False, "Please wait 60 seconds before requesting another OTP."

        conn.execute("""
            INSERT OR REPLACE INTO otp_verifications
            (username, otp_hash, expires_at, attempts, created_at)
            VALUES (?, ?, ?, 0, ?)
        """, (
            username,
            otp_hash,
            expires.isoformat(),
            now.isoformat()
        ))

    message = EmailMessage()
    message["Subject"] = "RecallDesk AI - Login OTP"
    message["From"] = smtp_email
    message["To"] = email
    message.set_content(
        f"Your RecallDesk AI login OTP is: {otp}\n\n"
        "This code expires in 5 minutes. Do not share it."
    )

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(smtp_email, smtp_password)
            server.send_message(message)

        return True, "OTP sent to your registered email."

    except Exception:
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute(
                "DELETE FROM otp_verifications WHERE username = ?",
                (username,)
            )
        return False, "Could not send OTP. Check Gmail configuration."


def verify_admin_otp(username, otp):
    initialize_otp_db()

    username = username.strip().lower()
    otp = otp.strip()

    if not re.fullmatch(r"\d{6}", otp):
        return False, "Enter a valid 6-digit OTP."

    now = datetime.now(timezone.utc)

    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute("""
            SELECT otp_hash, expires_at, attempts
            FROM otp_verifications
            WHERE username = ?
        """, (username,)).fetchone()

        if not row:
            return False, "No active OTP. Request a new one."

        otp_hash, expires_at, attempts = row

        if now >= datetime.fromisoformat(expires_at):
            conn.execute(
                "DELETE FROM otp_verifications WHERE username = ?",
                (username,)
            )
            return False, "OTP expired. Request a new one."

        if attempts >= 5:
            conn.execute(
                "DELETE FROM otp_verifications WHERE username = ?",
                (username,)
            )
            return False, "Too many incorrect attempts. Request a new OTP."

        if not secrets.compare_digest(
            hashlib.sha256(otp.encode()).hexdigest(),
            otp_hash
        ):
            conn.execute(
                "UPDATE otp_verifications SET attempts = attempts + 1 WHERE username = ?",
                (username,)
            )
            return False, "Incorrect OTP."

        conn.execute(
            "DELETE FROM otp_verifications WHERE username = ?",
            (username,)
        )

    return True, "OTP verified successfully."
