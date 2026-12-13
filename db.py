import sqlite3
import hashlib
import hmac
import os
from pathlib import Path
from datetime import datetime

DB_PATH = Path(os.getenv("LIFELINK_DB_PATH", "lifelink.db"))

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def _hash_password(password, salt=None):
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    return salt.hex() + "$" + digest.hex()

def _check_password(password, stored):
    try:
        salt_hex, digest_hex = stored.split("$", 1)
        candidate = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), 200_000)
        return hmac.compare_digest(candidate.hex(), digest_hex)
    except Exception:
        return False

def init_db():
    with connect() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL,
            city TEXT DEFAULT 'Chennai',
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            category TEXT NOT NULL,
            details TEXT NOT NULL,
            area TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Submitted',
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );
        CREATE TABLE IF NOT EXISTS ngos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            services TEXT,
            area TEXT,
            contact TEXT,
            submitted_by INTEGER,
            verification TEXT NOT NULL DEFAULT 'Pending review',
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            area TEXT,
            event_date TEXT,
            created_by INTEGER,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """)
        # Create a local demo admin only when the database is empty.
        count = c.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        if count == 0:
            c.execute(
                "INSERT INTO users(name,email,password_hash,role,city,created_at) VALUES(?,?,?,?,?,?)",
                ("Demo Administrator", "admin@example.com", _hash_password("ChangeMe123!"),
                 "Administrator", "Chennai", datetime.utcnow().isoformat(timespec="seconds"))
            )

def create_user(name, email, password, role, city):
    with connect() as c:
        try:
            c.execute("INSERT INTO users(name,email,password_hash,role,city,created_at) VALUES(?,?,?,?,?,?)",
                      (name, email, _hash_password(password), role, city, datetime.utcnow().isoformat(timespec="seconds")))
        except sqlite3.IntegrityError:
            raise ValueError("An account with that email already exists.")

def verify_user(email, password):
    with connect() as c:
        row = c.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if row and _check_password(password, row["password_hash"]):
            return dict(row)
    return None

def get_user(user_id):
    with connect() as c:
        row = c.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
        return dict(row) if row else None

def create_request(user_id, category, details, area):
    with connect() as c:
        c.execute("INSERT INTO requests(user_id,category,details,area,created_at) VALUES(?,?,?,?,?)",
                  (user_id, category, details, area, datetime.utcnow().isoformat(timespec="seconds")))

def list_requests(category=None, user_id=None, limit=50):
    sql = "SELECT r.*, u.name AS requester FROM requests r JOIN users u ON u.id=r.user_id WHERE 1=1"
    params = []
    if category:
        sql += " AND r.category=?"; params.append(category)
    if user_id:
        sql += " AND r.user_id=?"; params.append(user_id)
    sql += " ORDER BY r.id DESC LIMIT ?"; params.append(limit)
    with connect() as c:
        return [dict(x) for x in c.execute(sql, params).fetchall()]

def update_request_status(request_id, status):
    with connect() as c:
        c.execute("UPDATE requests SET status=? WHERE id=?", (status, request_id))

def list_ngos():
    with connect() as c:
        return [dict(x) for x in c.execute("SELECT * FROM ngos ORDER BY id DESC").fetchall()]

def add_ngo(name, services, area, contact, submitted_by):
    with connect() as c:
        c.execute("INSERT INTO ngos(name,services,area,contact,submitted_by,created_at) VALUES(?,?,?,?,?,?)",
                  (name, services, area, contact, submitted_by, datetime.utcnow().isoformat(timespec="seconds")))

def list_events():
    with connect() as c:
        return [dict(x) for x in c.execute("SELECT * FROM events ORDER BY event_date ASC").fetchall()]

def add_event(title, description, area, event_date, created_by):
    with connect() as c:
        c.execute("INSERT INTO events(title,description,area,event_date,created_by,created_at) VALUES(?,?,?,?,?,?)",
                  (title, description, area, event_date, created_by, datetime.utcnow().isoformat(timespec="seconds")))

def notifications_for(user_id):
    with connect() as c:
        return [dict(x) for x in c.execute("SELECT * FROM notifications WHERE user_id=? ORDER BY id DESC", (user_id,)).fetchall()]

def impact_stats():
    with connect() as c:
        requests = c.execute("SELECT COUNT(*) FROM requests").fetchone()[0]
        completed = c.execute("SELECT COUNT(*) FROM requests WHERE status='Completed'").fetchone()[0]
        ngos = c.execute("SELECT COUNT(*) FROM ngos").fetchone()[0]
        return {"requests": requests, "completed": completed, "ngos": ngos}
