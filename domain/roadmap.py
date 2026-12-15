"""Roadmap engine: rule evaluation, dependency ordering and deadlines.

The three building blocks of the domain layer live here:

* ``applicable_steps`` (RuleEvaluator) filters the catalogue by profile.
* ``order_steps`` (DependencyResolver) sorts steps topologically with
  Kahn's algorithm and detects cycles.
* ``compute_deadline`` (DeadlineCalculator) turns rules into dates.

``build_roadmap`` combines them and adds each step's status.
"""

from __future__ import annotations

import heapq
from dataclasses import dataclass
from datetime import date, timedelta

from .models import (
    ANY,
    DeadlineAnchor,
    DeadlineKind,
    NewcomerProfile,
    StepSpec,
    StepStatus,
)

DUE_SOON_DAYS = 7


class CycleError(ValueError):
    """Raised when the dependencies between steps contain a cycle."""

    def __init__(self, slugs: list[str]):
        self.slugs = sorted(slugs)
        super().__init__("Dependency cycle between steps: " + ", ".join(self.slugs))


@dataclass(frozen=True)
class PlannedStep:
    """A step as it appears in one user's roadmap."""

    slug: str
    deadline: date | None
    kind: DeadlineKind | None
    status: StepStatus
    blocked_by: tuple[str, ...]


# --------------------------------------------------------------------------
# RuleEvaluator
# --------------------------------------------------------------------------
def is_applicable(step: StepSpec, profile: NewcomerProfile) -> bool:
    """True if the step's rules match the profile."""
    if step.citizenship != ANY and step.citizenship != profile.citizenship:
        return False
    if step.purpose != ANY and step.purpose != profile.purpose:
        return False
    return step.required_flags <= profile.flags


def applicable_steps(steps: list[StepSpec], profile: NewcomerProfile) -> list[StepSpec]:
    """Keep only the steps that apply to this profile."""
    return [step for step in steps if is_applicable(step, profile)]


# --------------------------------------------------------------------------
# DependencyResolver
# --------------------------------------------------------------------------
def order_steps(steps: list[StepSpec]) -> list[StepSpec]:
    """Return the steps in an order that respects all dependencies.

    Dependencies on steps that are not in ``steps`` (because they do not
    apply to the user) are ignored. Among steps that are ready at the same
    time, the one with the lower ``position`` comes first, so the order is
    stable and predictable. Raises ``CycleError`` if no order exists.
    """
    by_slug = {step.slug: step for step in steps}
    indegree = {slug: 0 for slug in by_slug}
    dependants: dict[str, list[str]] = {slug: [] for slug in by_slug}
    for step in steps:
        for dep in step.depends_on:
            if dep in by_slug:
                indegree[step.slug] += 1
                dependants[dep].append(step.slug)

    ready = [(by_slug[s].position, s) for s, deg in indegree.items() if deg == 0]
    heapq.heapify(ready)
    ordered: list[StepSpec] = []
    while ready:
        _, slug = heapq.heappop(ready)
        ordered.append(by_slug[slug])
        for nxt in dependants[slug]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                heapq.heappush(ready, (by_slug[nxt].position, nxt))

    if len(ordered) != len(steps):
        raise CycleError([s for s, deg in indegree.items() if deg > 0])
    return ordered


# --------------------------------------------------------------------------
# DeadlineCalculator
# --------------------------------------------------------------------------
def compute_deadline(step: StepSpec, profile: NewcomerProfile) -> date | None:
    """Due date of a step for this profile, or None if it cannot be set."""
    anchors = {
        DeadlineAnchor.ARRIVAL: profile.arrival_date,
        DeadlineAnchor.MOVE_IN: profile.move_in_date,
        DeadlineAnchor.VISA_EXPIRY: profile.visa_expiry,
    }
    base = anchors.get(step.anchor)
    if base is None:
        return None
    return base + timedelta(days=step.offset_days)


def _status(deadline: date | None, done: bool, blocked_by: tuple[str, ...], today: date) -> StepStatus:
    if done:
        return StepStatus.DONE
    if blocked_by:
        return StepStatus.BLOCKED
    if deadline is not None:
        if deadline < today:
            return StepStatus.OVERDUE
        if (deadline - today).days <= DUE_SOON_DAYS:
            return StepStatus.DUE_SOON
    return StepStatus.OPEN


def build_roadmap(
    steps: list[StepSpec],
    profile: NewcomerProfile,
    done: set[str],
    today: date,
) -> list[PlannedStep]:
    """Applicable steps, in dependency order, with deadline and status."""
    plan: list[PlannedStep] = []
    selected = order_steps(applicable_steps(steps, profile))
    in_plan = {step.slug for step in selected}
    for step in selected:
        deadline = compute_deadline(step, profile)
        blocked_by = tuple(dep for dep in step.depends_on if dep in in_plan and dep not in done)
        status = _status(deadline, step.slug in done, blocked_by, today)
        plan.append(
            PlannedStep(
                slug=step.slug,
                deadline=deadline,
                kind=step.kind if deadline else None,
                status=status,
                blocked_by=blocked_by,
            )
        )
    return plan
