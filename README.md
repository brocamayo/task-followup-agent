# task-followup-agent

A small CLI that helps you triage overdue follow-up items. It pulls open
tasks past their due date, asks Claude for a quick urgency read and a
drafted follow-up message, and lets you act on each one interactively —
mark it done, snooze it, or copy the draft to your clipboard.

## Why

Most "things I owe someone a follow-up on" lists rot in a spreadsheet or an
inbox. This tool is a minimal pattern for turning that list into something
you actually work through: a short queue, a suggested message for each
item, and one keystroke per decision.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env   # add your ANTHROPIC_API_KEY
python seed_demo_data.py
```

The demo runs entirely against a local SQLite file (`demo_tasks.db`) seeded
with synthetic overdue tasks — no real credentials or accounts needed.

## Usage

```bash
python -m followup.cli list      # see what's overdue
python -m followup.cli triage    # walk through each item with Claude's help
```

`triage` shows Claude's urgency assessment and a drafted follow-up for each
task, then asks what to do: mark it `done`, `snooze` it for N days, `copy`
the draft to your clipboard, or `skip` it for now.

## Swapping in a real data source

Tasks come from anything implementing the `TaskSource` interface in
`followup/sources/base.py`. Two implementations are included:

- `followup/sources/sqlite_demo.py` — the default, backed by the local
  SQLite file.
- `followup/sources/graph.py` — a pattern for pulling tasks from a
  Microsoft Graph list (e.g. a SharePoint list) via MSAL device-code auth.
  Set `TASK_SOURCE=graph` and fill in the `GRAPH_*` values in `.env`, after
  adjusting the field mapping to match your list's actual columns. This is
  a starting point, not a drop-in — it's included to show the shape of a
  real integration, not because the demo needs it.

## License

MIT — see [LICENSE](LICENSE).
