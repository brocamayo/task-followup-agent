"""
Populate demo_tasks.db with synthetic overdue follow-up tasks.
Safe to re-run — drops and recreates the table each time.
"""
import sqlite3
from datetime import date, timedelta
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "demo_tasks.db"

DEMO_TASKS = [
    ("Renew annual support contract", "Contoso IT Services", 14,
     "Support contract lapses this week; renewal quote was sent but never confirmed."),
    ("Chase signed NDA", "Fabrikam Legal", 9,
     "NDA was sent for signature ahead of the vendor kickoff; no response yet."),
    ("Confirm delivery window", "Northwind Logistics", 5,
     "Shipment was due Monday; no tracking update since Friday."),
    ("Follow up on invoice discrepancy", "Adventure Works Supply", 21,
     "Invoice total doesn't match the PO; flagged to accounting, no reply."),
    ("Get sign-off on revised SOW", "Tailspin Consulting", 3,
     "Scope changes were sent for approval before work resumes."),
    ("Request updated W-9", "Globex Materials", 30,
     "Finance needs this on file before the next payment run."),
    ("Confirm onboarding call time", "Initech Partners", 1,
     "Proposed three time slots last week; no response yet."),
    ("Check on backordered part", "Wonka Components", 12,
     "Part was backordered with a 'two week' estimate that has passed."),
]


def main() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            owner TEXT NOT NULL,
            due_date TEXT NOT NULL,
            last_contact_date TEXT,
            status TEXT NOT NULL DEFAULT 'open',
            snoozed_until TEXT
        )
        """
    )

    today = date.today()
    for title, owner, days_overdue, description in DEMO_TASKS:
        due = today - timedelta(days=days_overdue)
        conn.execute(
            "INSERT INTO tasks (title, description, owner, due_date) VALUES (?, ?, ?, ?)",
            (title, description, owner, due.isoformat()),
        )

    conn.commit()
    conn.close()
    print(f"Seeded {len(DEMO_TASKS)} demo tasks into {DB_PATH}")


if __name__ == "__main__":
    main()
