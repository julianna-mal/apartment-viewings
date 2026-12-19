"""UC2 Request Viewing and the ViewingRequest life cycle."""
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from .db import connect, timestamp


class DomainError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


# The single transition table: (current status, event) -> (new status, guard).
TRANSITIONS = {
    ("Requested", "confirm"): ("Confirmed", "before_start"),
    ("Requested", "rejectViewing"): ("Rejected", "always"),
    ("Requested", "cancel"): ("Cancelled", "before_start"),
    ("Confirmed", "cancel"): ("Cancelled", "before_start"),
    ("Confirmed", "complete"): ("Completed", "after_end"),
}


class ViewingService:
    def __init__(self, path, clock=None):
        self.path = path
        self.clock = clock or (lambda: datetime.now(timezone.utc))

    def available_slots(self, apartment_id):
        with closing(connect(self.path)) as db:
            apartment = db.execute(
                "SELECT published FROM apartments WHERE id = ?", (apartment_id,)
            ).fetchone()
            if apartment is None or not apartment["published"]:
                raise DomainError(404, "Published apartment not found")
            rows = db.execute("""
                SELECT s.* FROM viewing_slots s
                WHERE s.apartment_id = ? AND s.starts_at > ?
                AND NOT EXISTS (
                    SELECT 1 FROM viewing_requests r WHERE r.viewing_slot_id = s.id
                    AND r.status IN ('Requested', 'Confirmed')
                ) ORDER BY s.starts_at
                """, (apartment_id, timestamp(self.clock()))).fetchall()
            return [dict(row) for row in rows]

    def request_viewing(self, tenant_id, viewing_slot_id):
        with closing(connect(self.path)) as db, db:
            # Lock before checking; an index also enforces BR-1 in SQLite.
            db.execute("BEGIN IMMEDIATE")
            if not db.execute("SELECT id FROM tenants WHERE id = ?", (tenant_id,)).fetchone():
                raise DomainError(404, "Tenant not found")
            slot = db.execute("""
                SELECT s.*, a.published FROM viewing_slots s
                JOIN apartments a ON a.id = s.apartment_id WHERE s.id = ?
                """, (viewing_slot_id,)).fetchone()
            if slot is None or not slot["published"]:
                raise DomainError(404, "Viewing slot not found")
            now = timestamp(self.clock())
            if slot["starts_at"] <= now:
                raise DomainError(422, "Viewing slot must be in the future")
            active = db.execute("""
                SELECT id FROM viewing_requests WHERE viewing_slot_id = ?
                AND status IN ('Requested', 'Confirmed')
                """, (viewing_slot_id,)).fetchone()
            if active:
                raise DomainError(409, "Viewing slot is no longer available")
            try:
                cursor = db.execute("""
                    INSERT INTO viewing_requests
                    (tenant_id, viewing_slot_id, requested_at, status)
                    VALUES (?, ?, ?, 'Requested')
                    """, (tenant_id, viewing_slot_id, now))
            except sqlite3.IntegrityError as exc:
                if "viewing_requests.viewing_slot_id" in str(exc):
                    raise DomainError(409, "Viewing slot is no longer available") from exc
                raise
            return dict(db.execute("SELECT * FROM viewing_requests WHERE id = ?",
                                   (cursor.lastrowid,)).fetchone())

    def get_request(self, request_id):
        with closing(connect(self.path)) as db:
            row = db.execute("SELECT * FROM viewing_requests WHERE id = ?",
                             (request_id,)).fetchone()
            if row is None:
                raise DomainError(404, "Viewing request not found")
            return dict(row)

    def transition(self, request_id, event):
        with closing(connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            request = db.execute("""
                SELECT r.*, s.starts_at, s.ends_at FROM viewing_requests r
                JOIN viewing_slots s ON s.id = r.viewing_slot_id WHERE r.id = ?
                """, (request_id,)).fetchone()
            if request is None:
                raise DomainError(404, "Viewing request not found")
            rule = TRANSITIONS.get((request["status"], event))
            if rule is None:
                raise DomainError(409, "Transition is not allowed")
            new_status, guard = rule
            now = timestamp(self.clock())
            if guard == "before_start" and now >= request["starts_at"]:
                raise DomainError(422, "Viewing has already started")
            if guard == "after_end" and now < request["ends_at"]:
                raise DomainError(422, "Viewing has not ended")
            # The calendar adapter is local storage, not an external HTTPS service.
            if new_status == "Confirmed":
                db.execute("INSERT INTO calendar_events VALUES (?, ?, ?)",
                           (request_id, request["starts_at"], request["ends_at"]))
            elif request["status"] == "Confirmed" and new_status == "Cancelled":
                db.execute("DELETE FROM calendar_events WHERE viewing_request_id = ?",
                           (request_id,))
            db.execute("UPDATE viewing_requests SET status = ? WHERE id = ?",
                       (new_status, request_id))
            return dict(db.execute("SELECT * FROM viewing_requests WHERE id = ?",
                                   (request_id,)).fetchone())
