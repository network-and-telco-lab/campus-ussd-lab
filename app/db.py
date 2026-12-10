import hashlib
import hmac
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from .config import settings

SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (session_id TEXT PRIMARY KEY, phone_hash TEXT NOT NULL, service_code TEXT NOT NULL, last_text TEXT, last_response TEXT, updated_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS workshops (id INTEGER PRIMARY KEY, name TEXT NOT NULL, starts_at TEXT NOT NULL, capacity INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS registrations (id INTEGER PRIMARY KEY, workshop_id INTEGER NOT NULL REFERENCES workshops(id), phone_hash TEXT NOT NULL, reference TEXT NOT NULL UNIQUE, UNIQUE(workshop_id, phone_hash));
CREATE TABLE IF NOT EXISTS requests (id INTEGER PRIMARY KEY, category TEXT NOT NULL, phone_hash TEXT NOT NULL, reference TEXT NOT NULL UNIQUE, status TEXT NOT NULL DEFAULT 'REÇUE', created_at TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS idx_requests_owner ON requests(phone_hash);
"""

def now(): return datetime.now(timezone.utc).isoformat()
def phone_hash(phone: str) -> str: return hmac.new(settings.app_secret.encode(), phone.encode(), hashlib.sha256).hexdigest()

@contextmanager
def connect():
    path = Path(settings.database_path); path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path, timeout=10, isolation_level=None); con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    try: yield con
    finally: con.close()

def init_db(seed=True):
    with connect() as con:
        con.executescript(SCHEMA)
        if seed and con.execute("SELECT COUNT(*) FROM workshops").fetchone()[0] == 0:
            con.executemany("INSERT INTO workshops(name, starts_at, capacity) VALUES (?,?,?)", [("Réseaux sans stress", "Mardi 14h", 2), ("Linux en pratique", "Jeudi 16h", 3)])

