"""Value objects used by the roadmap engine."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import StrEnum

ANY = "any"


class DeadlineAnchor(StrEnum):
    """The profile date a deadline is counted from."""

    NONE = "none"
    ARRIVAL = "arrival"
    MOVE_IN = "move_in"
    VISA_EXPIRY = "visa_expiry"


class DeadlineKind(StrEnum):
    """Whether a date is set by law or only recommended by the app."""

    LEGAL = "legal"
    RECOMMENDED = "recommended"


class StepStatus(StrEnum):
    """State of one step in a user's roadmap."""

    DONE = "done"
    BLOCKED = "blocked"
    OVERDUE = "overdue"
    DUE_SOON = "due_soon"
    OPEN = "open"


@dataclass(frozen=True)
class NewcomerProfile:
    """The facts about a newcomer that the rules look at."""

    arrival_date: date
    citizenship: str  # "eu" or "non_eu"
    purpose: str  # "study", "work" or "other"
    move_in_date: date | None = None
    visa_expiry: date | None = None
    flags: frozenset[str] = field(default_factory=frozenset)


@dataclass(frozen=True)
class StepSpec:
    """One administrative step from the catalogue, reduced to its rules.

    ``citizenship`` and ``purpose`` restrict the target group (``ANY`` means
    everyone). ``required_flags`` must all be set in the profile, for example
    ``has_blocked_account``. ``depends_on`` lists slugs of steps that must be
    done first. The deadline is ``anchor`` + ``offset_days``.
    """

    slug: str
    citizenship: str = ANY
    purpose: str = ANY
    required_flags: frozenset[str] = field(default_factory=frozenset)
    depends_on: tuple[str, ...] = ()
    anchor: DeadlineAnchor = DeadlineAnchor.NONE
    offset_days: int = 0
    kind: DeadlineKind = DeadlineKind.RECOMMENDED
    position: int = 0  # tie-breaker for a stable, readable order
