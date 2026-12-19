"""SQLite schema, connection and repeatable demo data."""
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone


def timestamp(value):
    return value.astimezone(timezone.utc).isoformat(timespec="microseconds")


def connect(path):
    connection = sqlite3.connect(path, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


SCHEMA = """
CREATE TABLE IF NOT EXISTS tenants (
    id INTEGER PRIMARY KEY,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS landlords (
    id INTEGER PRIMARY KEY,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS apartments (
    id INTEGER PRIMARY KEY,
    landlord_id INTEGER NOT NULL REFERENCES landlords(id),
    address TEXT NOT NULL,
    description TEXT NOT NULL,
    monthly_rent DECIMAL NOT NULL CHECK(monthly_rent >= 0),
    published INTEGER NOT NULL CHECK(published IN (0, 1))
);
CREATE TABLE IF NOT EXISTS viewing_slots (
    id INTEGER PRIMARY KEY,
    apartment_id INTEGER NOT NULL REFERENCES apartments(id),
    starts_at TEXT NOT NULL,
    ends_at TEXT NOT NULL CHECK(ends_at > starts_at)
);
CREATE TABLE IF NOT EXISTS viewing_requests (
    id INTEGER PRIMARY KEY,
    tenant_id INTEGER NOT NULL REFERENCES tenants(id),
    viewing_slot_id INTEGER NOT NULL REFERENCES viewing_slots(id),
    requested_at TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN
       ('Requested', 'Confirmed', 'Rejected', 'Cancelled', 'Completed'))
);
CREATE UNIQUE INDEX IF NOT EXISTS one_active_request_per_slot
ON viewing_requests(viewing_slot_id)
WHERE status IN ('Requested', 'Confirmed');

-- Local stand-in for the external Calendar Service; no network calls.
CREATE TABLE IF NOT EXISTS calendar_events (
    viewing_request_id INTEGER PRIMARY KEY REFERENCES viewing_requests(id),
    starts_at TEXT NOT NULL,
    ends_at TEXT NOT NULL
);
"""


def initialize(path, now=None):
    now = now or datetime.now(timezone.utc)
    with closing(connect(path)) as db, db:
        db.executescript(SCHEMA)
        db.executemany("INSERT OR IGNORE INTO tenants VALUES (?, ?, ?)", [
            (1, "Olena Tenant", "olena@example.test"),
            (2, "Andrii Tenant", "andrii@example.test"),
        ])
        db.execute("INSERT OR IGNORE INTO landlords VALUES (1, ?, ?)",
                   ("Ivan Landlord", "ivan@example.test"))
        db.executemany("INSERT OR IGNORE INTO apartments VALUES (?, ?, ?, ?, ?, ?)", [
            (1, 1, "15 Example Street", "Two-room apartment", 15000, 1),
            (2, 1, "20 Example Street", "No viewing slots", 12000, 1),
            (3, 1, "30 Example Street", "Unpublished apartment", 17000, 0),
        ])
        for slot_id, apartment_id, offset in [(1, 1, 1), (2, 1, -1), (3, 1, 2), (4, 3, 1)]:
            start = now + timedelta(days=offset)
            db.execute("INSERT OR IGNORE INTO viewing_slots VALUES (?, ?, ?, ?)",
                       (slot_id, apartment_id, timestamp(start),
                        timestamp(start + timedelta(minutes=30))))
