"""Application service that builds a user's roadmap from the database.

It is the only place where the Django models and the domain layer meet:
rows are turned into domain value objects, the engine runs, and the result
is joined back with the rows for display.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from django.utils import timezone

from catalog.models import Document, Step, load_specs
from domain import NewcomerProfile, PlannedStep, StepStatus, build_roadmap

from .models import DocumentCheck, StepProgress


@dataclass
class RoadmapItem:
    """One row of the roadmap page: domain result plus display data."""

    number: int
    step: Step
    plan: PlannedStep
    documents: list[Document]
    checked_ids: set[int]
    blocked_by_titles: list[str]

    @property
    def documents_done(self) -> int:
        return sum(1 for d in self.documents if d.id in self.checked_ids)

    @property
    def status(self) -> str:
        return self.plan.status.value

    @property
    def days_left(self) -> int | None:
        if self.plan.deadline is None:
            return None
        return (self.plan.deadline - timezone.localdate()).days


@dataclass
class Roadmap:
    items: list[RoadmapItem]

    @property
    def total(self) -> int:
        return len(self.items)

    @property
    def done(self) -> int:
        return sum(1 for i in self.items if i.plan.status == StepStatus.DONE)

    @property
    def percent(self) -> int:
        return round(100 * self.done / self.total) if self.total else 0

    def next_actions(self, limit: int = 3) -> list[RoadmapItem]:
        """Open steps the user can start now, most urgent first (US08)."""
        startable = [
            i for i in self.items if i.plan.status in (StepStatus.OVERDUE, StepStatus.DUE_SOON, StepStatus.OPEN)
        ]
        startable.sort(key=lambda i: (i.plan.deadline or date.max, i.number))
        return startable[:limit]

    def upcoming_deadlines(self) -> list[RoadmapItem]:
        items = [i for i in self.items if i.plan.deadline and i.plan.status != StepStatus.DONE]
        return sorted(items, key=lambda i: i.plan.deadline)


def _assemble(profile: NewcomerProfile, done: set[str], checked: set[int], today: date) -> Roadmap:
    """Run the engine for one profile and join the result with the catalogue rows."""
    specs, rows = load_specs()
    docs_by_step: dict[int, list[Document]] = {}
    for doc in Document.objects.all():
        docs_by_step.setdefault(doc.step_id, []).append(doc)

    items = []
    for number, planned in enumerate(build_roadmap(specs, profile, done, today), start=1):
        row = rows[planned.slug]
        items.append(
            RoadmapItem(
                number=number,
                step=row,
                plan=planned,
                documents=docs_by_step.get(row.id, []),
                checked_ids=checked,
                blocked_by_titles=[rows[s].title for s in planned.blocked_by],
            )
        )
    return Roadmap(items=items)


def build_user_roadmap(user, today: date | None = None) -> Roadmap:
    today = today or timezone.localdate()
    done = set(StepProgress.objects.filter(user=user).values_list("step__slug", flat=True))
    checked = set(DocumentCheck.objects.filter(user=user).values_list("document_id", flat=True))
    return _assemble(user.profile.to_domain(), done, checked, today)


def build_example_roadmap() -> Roadmap:
    """The example on the start page: a non-EU student, eight days after moving in."""
    today = timezone.localdate()
    profile = NewcomerProfile(
        arrival_date=today - timedelta(days=10),
        move_in_date=today - timedelta(days=8),
        citizenship="non_eu",
        purpose="study",
        visa_expiry=today + timedelta(days=75),
    )
    return _assemble(profile, {"book-buergeramt-appointment", "wohnungsgeberbestaetigung"}, set(), today)
