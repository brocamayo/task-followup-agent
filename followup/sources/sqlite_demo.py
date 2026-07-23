"""
Default backend for the demo: a local SQLite file seeded by seed_demo_data.py.
No credentials or network access required.
"""
import sqlite3
from datetime import date
from pathlib import Path
from typing import Optional

from .base import Task, TaskSource

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent.parent / "demo_tasks.db"


class SqliteDemoSource(TaskSource):
    def __init__(self, db_path: "str | Path" = DEFAULT_DB_PATH):
        self.db_path = Path(db_path)
        if not self.db_path.exists():
            raise FileNotFoundError(
                f"{self.db_path} not found — run `python seed_demo_data.py` first."
            )

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def list_overdue(self, as_of: Optional[date] = None) -> list[Task]:
        as_of = as_of or date.today()
        conn = self._connect()
        try:
            rows = conn.execute(
                "SELECT * FROM tasks WHERE status = 'open' AND due_date < ? "
                "AND (snoozed_until IS NULL OR snoozed_until <= ?) "
                "ORDER BY due_date ASC",
                (as_of.isoformat(), as_of.isoformat()),
            ).fetchall()
        finally:
            conn.close()
        return [self._row_to_task(r) for r in rows]

    def mark_done(self, task_id: str) -> None:
        conn = self._connect()
        try:
            conn.execute("UPDATE tasks SET status = 'done' WHERE id = ?", (task_id,))
            conn.commit()
        finally:
            conn.close()

    def snooze(self, task_id: str, until: date) -> None:
        conn = self._connect()
        try:
            conn.execute(
                "UPDATE tasks SET snoozed_until = ? WHERE id = ?",
                (until.isoformat(), task_id),
            )
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def _row_to_task(row: sqlite3.Row) -> Task:
        return Task(
            id=str(row["id"]),
            title=row["title"],
            description=row["description"],
            owner=row["owner"],
            due_date=date.fromisoformat(row["due_date"]),
            last_contact_date=(
                date.fromisoformat(row["last_contact_date"])
                if row["last_contact_date"]
                else None
            ),
            status=row["status"],
            snoozed_until=(
                date.fromisoformat(row["snoozed_until"]) if row["snoozed_until"] else None
            ),
        )
