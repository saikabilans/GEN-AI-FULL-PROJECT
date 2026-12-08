"""Human approval queue stored in a small SQLite database."""
import json
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_FILE = PROJECT_ROOT / "models" / "task6_approvals.sqlite3"

def connect_database():
    DATABASE_FILE.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_FILE)
    connection.row_factory = sqlite3.Row
    connection.execute("""
        CREATE TABLE IF NOT EXISTS pending_actions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT NOT NULL,
            action_type TEXT NOT NULL,
            action_data TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'PENDING',
            created_at TEXT NOT NULL,
            decided_at TEXT
        )
    """)
    connection.commit()
    return connection

def create_pending_action(run_id, action_type, action_data):
    with connect_database() as db:
        cursor = db.execute(
            """INSERT INTO pending_actions
            (run_id, action_type, action_data, status, created_at)
            VALUES (?, ?, ?, 'PENDING', ?)""",
            (run_id, action_type, json.dumps(action_data),
             datetime.now(timezone.utc).isoformat())
        )
        row = db.execute(
            "SELECT * FROM pending_actions WHERE id=?", (cursor.lastrowid,)
        ).fetchone()
        return dict(row)

def list_pending_actions():
    with connect_database() as db:
        rows = db.execute(
            "SELECT * FROM pending_actions ORDER BY id DESC"
        ).fetchall()
        return [dict(row) for row in rows]

def decide_action(action_id, decision):
    decision = decision.upper()
    if decision not in ("APPROVED", "REJECTED"):
        raise ValueError("Decision must be APPROVED or REJECTED.")
    with connect_database() as db:
        row = db.execute(
            "SELECT * FROM pending_actions WHERE id=?", (action_id,)
        ).fetchone()
        if row is None:
            raise ValueError("Approval request not found.")
        if row["status"] != "PENDING":
            raise ValueError("This request was already decided.")
        db.execute(
            "UPDATE pending_actions SET status=?, decided_at=? WHERE id=?",
            (decision, datetime.now(timezone.utc).isoformat(), action_id)
        )
        updated = db.execute(
            "SELECT * FROM pending_actions WHERE id=?", (action_id,)
        ).fetchone()
        return dict(updated)
