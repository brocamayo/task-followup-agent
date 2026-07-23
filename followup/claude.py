"""
Claude-assisted urgency summary and follow-up drafting for a single task.
"""
import anthropic

from .sources.base import Task

_MARKER_URGENCY = "URGENCY:"
_MARKER_DRAFT = "DRAFT:"


def summarize_and_draft(task: Task) -> dict:
    """
    Ask Claude for a one-line urgency assessment and a short drafted
    follow-up message for the given overdue task.
    """
    client = anthropic.Anthropic()

    prompt = f"""You are helping a busy professional triage an overdue follow-up task.

Task: {task.title}
Owner: {task.owner}
Due date: {task.due_date.isoformat()}
Details: {task.description}

Respond in exactly this format, nothing else:

{_MARKER_URGENCY} <one short sentence assessing how urgent this is and why>
{_MARKER_DRAFT} <a brief, friendly follow-up message (2-3 sentences) the owner could send>
"""

    response = client.messages.create(
        model="claude-opus-4-8",
        max_tokens=400,
        messages=[{"role": "user", "content": prompt}],
    )
    text = response.content[0].text

    urgency, draft = "", ""
    if _MARKER_DRAFT in text:
        head, draft = text.split(_MARKER_DRAFT, 1)
        draft = draft.strip()
    else:
        head = text
    if _MARKER_URGENCY in head:
        urgency = head.split(_MARKER_URGENCY, 1)[1].strip()

    return {"urgency": urgency or "Unable to assess.", "draft": draft or text.strip()}
