import os
from datetime import date, timedelta

import click
import pyperclip
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

from .claude import summarize_and_draft
from .sources.base import TaskSource

load_dotenv()
console = Console()


def get_source() -> TaskSource:
    backend = os.getenv("TASK_SOURCE", "sqlite").lower()
    if backend == "graph":
        from .sources.graph import GraphListSource

        return GraphListSource()
    from .sources.sqlite_demo import SqliteDemoSource

    return SqliteDemoSource()


@click.group()
def cli():
    """Task Follow-Up Agent — Claude-assisted triage for overdue follow-ups."""


@cli.command(name="list")
def list_tasks():
    """List all overdue tasks."""
    tasks = get_source().list_overdue()
    if not tasks:
        console.print("[green]No overdue tasks. Nice.[/green]")
        return

    table = Table(title="Overdue Tasks")
    table.add_column("ID")
    table.add_column("Title")
    table.add_column("Owner")
    table.add_column("Due")
    table.add_column("Days Overdue", justify="right")

    today = date.today()
    for t in tasks:
        table.add_row(t.id, t.title, t.owner, str(t.due_date), str((today - t.due_date).days))
    console.print(table)


@cli.command()
def triage():
    """Walk through overdue tasks one at a time with Claude-drafted follow-ups."""
    source = get_source()
    tasks = source.list_overdue()
    if not tasks:
        console.print("[green]No overdue tasks to triage.[/green]")
        return

    for t in tasks:
        console.rule(f"[bold]{t.title}[/bold]")
        console.print(f"Owner: {t.owner}   Due: {t.due_date}")
        console.print(t.description)

        with console.status("Asking Claude..."):
            result = summarize_and_draft(t)

        console.print(f"\n[yellow]Urgency:[/yellow] {result['urgency']}")
        console.print(f"\n[cyan]Drafted follow-up:[/cyan]\n{result['draft']}\n")

        action = click.prompt(
            "Action", type=click.Choice(["done", "snooze", "copy", "skip"]), default="skip"
        )
        if action == "done":
            source.mark_done(t.id)
            console.print("[green]Marked done.[/green]")
        elif action == "snooze":
            days = click.prompt("Snooze for how many days?", type=int, default=3)
            source.snooze(t.id, date.today() + timedelta(days=days))
            console.print(f"[blue]Snoozed {days} days.[/blue]")
        elif action == "copy":
            pyperclip.copy(result["draft"])
            console.print("[magenta]Draft copied to clipboard.[/magenta]")
        else:
            console.print("Skipped.")


if __name__ == "__main__":
    cli()
