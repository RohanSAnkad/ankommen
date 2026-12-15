"""Calendar export of the user's deadlines as an iCalendar file (US09)."""

from datetime import timedelta

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import redirect
from django.utils import timezone

from roadmap.services import build_user_roadmap

PRODID = "-//Ankommen//Berlin newcomer roadmap//EN"


def _escape(text: str) -> str:
    """Escape text values as required by RFC 5545, section 3.3.11."""
    return text.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _fold(line: str) -> str:
    """Fold lines longer than 75 octets (RFC 5545, section 3.1)."""
    raw = line.encode("utf-8")
    if len(raw) <= 75:
        return line
    parts, current = [], b""
    for char in line:
        encoded = char.encode("utf-8")
        if len(current) + len(encoded) > 74:
            parts.append(current.decode("utf-8"))
            current = b""
        current += encoded
    parts.append(current.decode("utf-8"))
    return "\r\n ".join(parts)


def build_ics(roadmap, base_url: str) -> str:
    stamp = timezone.now().strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", f"PRODID:{PRODID}", "CALSCALE:GREGORIAN", "METHOD:PUBLISH"]
    for item in roadmap.upcoming_deadlines():
        due = item.plan.deadline
        kind = "Legal deadline" if item.plan.kind and item.plan.kind.value == "legal" else "Recommended date"
        description = f"{kind}. {item.step.summary} Details: {base_url}{item.step.slug}/"
        lines += [
            "BEGIN:VEVENT",
            f"UID:{item.step.slug}-{due:%Y%m%d}@ankommen",
            f"DTSTAMP:{stamp}",
            f"DTSTART;VALUE=DATE:{due:%Y%m%d}",
            f"DTEND;VALUE=DATE:{due + timedelta(days=1):%Y%m%d}",
            f"SUMMARY:{_escape('Ankommen: ' + item.step.title)}",
            f"DESCRIPTION:{_escape(description)}",
            "END:VEVENT",
        ]
    lines.append("END:VCALENDAR")
    return "\r\n".join(_fold(line) for line in lines) + "\r\n"


@login_required
def download(request):
    if not hasattr(request.user, "profile"):
        return redirect("profile_edit")
    roadmap = build_user_roadmap(request.user)
    base_url = request.build_absolute_uri("/steps/")
    response = HttpResponse(build_ics(roadmap, base_url), content_type="text/calendar; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="ankommen-deadlines.ics"'
    return response
