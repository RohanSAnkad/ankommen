"""Small display helpers. Status is always written out in words (NF8)."""

from django import template

register = template.Library()

STATUS_LABELS = {
    "done": "Done",
    "blocked": "Waiting for earlier steps",
    "overdue": "Overdue",
    "due_soon": "Due soon",
    "open": "To do",
}


@register.filter
def status_label(status: str) -> str:
    return STATUS_LABELS.get(status, status)


@register.filter
def days_text(days):
    """Human wording for the number of days until a deadline."""
    if days is None:
        return ""
    if days < -1:
        return f"{-days} days overdue"
    if days == -1:
        return "1 day overdue"
    if days == 0:
        return "due today"
    if days == 1:
        return "due tomorrow"
    return f"in {days} days"
