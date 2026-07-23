from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass
class Task:
    id: str
    title: str
    description: str
    owner: str
    due_date: date
    last_contact_date: Optional[date]
    status: str
    snoozed_until: Optional[date] = None


class TaskSource(ABC):
    """Interface for anywhere overdue follow-up items might live."""

    @abstractmethod
    def list_overdue(self, as_of: Optional[date] = None) -> list[Task]:
        ...

    @abstractmethod
    def mark_done(self, task_id: str) -> None:
        ...

    @abstractmethod
    def snooze(self, task_id: str, until: date) -> None:
        ...
