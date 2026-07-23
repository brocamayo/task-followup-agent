"""
Optional Microsoft Graph-backed TaskSource.

Demonstrates the pattern for wiring this tool up to a real Microsoft Graph
list (e.g. a SharePoint list) using MSAL device-code authentication. This is
NOT required to run the demo — the SQLite-backed source is the default and
needs no credentials. Set TASK_SOURCE=graph and fill in the GRAPH_* values in
.env to use this instead, after adjusting the field mapping below to match
your list's actual columns.
"""
import os
from datetime import date
from typing import Optional

import msal
import requests

from .base import Task, TaskSource

GRAPH_SCOPES = ["Sites.ReadWrite.All"]


class GraphListSource(TaskSource):
    def __init__(self):
        self.tenant_id = os.environ["GRAPH_TENANT_ID"]
        self.client_id = os.environ["GRAPH_CLIENT_ID"]
        self.site_id = os.environ["GRAPH_SITE_ID"]
        self.list_id = os.environ["GRAPH_LIST_ID"]
        self._token: Optional[str] = None

    def _get_token(self) -> str:
        if self._token:
            return self._token
        app = msal.PublicClientApplication(
            self.client_id,
            authority=f"https://login.microsoftonline.com/{self.tenant_id}",
        )
        flow = app.initiate_device_flow(scopes=GRAPH_SCOPES)
        if "user_code" not in flow:
            raise RuntimeError("Failed to start Microsoft Graph device flow")
        print(flow["message"])
        result = app.acquire_token_by_device_flow(flow)
        if "access_token" not in result:
            raise RuntimeError(result.get("error_description", "Graph auth failed"))
        self._token = result["access_token"]
        return self._token

    def _headers(self) -> dict:
        return {"Authorization": f"Bearer {self._get_token()}"}

    def list_overdue(self, as_of: Optional[date] = None) -> list[Task]:
        as_of = as_of or date.today()
        url = (
            f"https://graph.microsoft.com/v1.0/sites/{self.site_id}"
            f"/lists/{self.list_id}/items?expand=fields"
        )
        resp = requests.get(url, headers=self._headers(), timeout=30)
        resp.raise_for_status()

        tasks = []
        for item in resp.json().get("value", []):
            f = item["fields"]
            due = date.fromisoformat(f["DueDate"][:10])
            if due >= as_of:
                continue
            tasks.append(
                Task(
                    id=item["id"],
                    title=f.get("Title", ""),
                    description=f.get("Description", ""),
                    owner=f.get("Owner", ""),
                    due_date=due,
                    last_contact_date=None,
                    status="open",
                )
            )
        return tasks

    def mark_done(self, task_id: str) -> None:
        url = (
            f"https://graph.microsoft.com/v1.0/sites/{self.site_id}"
            f"/lists/{self.list_id}/items/{task_id}/fields"
        )
        resp = requests.patch(
            url, headers=self._headers(), json={"Status": "Done"}, timeout=30
        )
        resp.raise_for_status()

    def snooze(self, task_id: str, until: date) -> None:
        url = (
            f"https://graph.microsoft.com/v1.0/sites/{self.site_id}"
            f"/lists/{self.list_id}/items/{task_id}/fields"
        )
        resp = requests.patch(
            url,
            headers=self._headers(),
            json={"DueDate": until.isoformat()},
            timeout=30,
        )
        resp.raise_for_status()
