"""Unit tests of the domain layer (US03, US04, US05). No database needed."""

from datetime import date

import pytest

from domain import (
    CycleError,
    DeadlineAnchor,
    DeadlineKind,
    NewcomerProfile,
    StepSpec,
    StepStatus,
    applicable_steps,
    build_roadmap,
    compute_deadline,
    order_steps,
)

TODAY = date(2027, 3, 5)


def profile(**kw):
    data = dict(arrival_date=date(2027, 3, 1), move_in_date=date(2027, 3, 1), citizenship="non_eu", purpose="study")
    data.update(kw)
    return NewcomerProfile(**data)


# ---------------------------------------------------------------- RuleEvaluator
class TestRules:
    steps = [
        StepSpec("anmeldung"),
        StepSpec("permit-study", citizenship="non_eu", purpose="study"),
        StepSpec("permit-work", citizenship="non_eu", purpose="work"),
        StepSpec("eu-only", citizenship="eu"),
        StepSpec("licence", citizenship="non_eu", required_flags=frozenset({"has_foreign_licence"})),
    ]

    def slugs(self, prof):
        return {s.slug for s in applicable_steps(self.steps, prof)}

    def test_non_eu_student_gets_study_permit_only(self):
        assert self.slugs(profile()) == {"anmeldung", "permit-study"}

    def test_eu_citizen_gets_no_residence_permit(self):
        assert self.slugs(profile(citizenship="eu", purpose="work")) == {"anmeldung", "eu-only"}

    def test_flag_is_required(self):
        with_licence = profile(flags=frozenset({"has_foreign_licence"}))
        assert "licence" in self.slugs(with_licence)
        assert "licence" not in self.slugs(profile())


# ---------------------------------------------------------- DependencyResolver
def test_dependencies_come_first():
    steps = [
        StepSpec("tax-id", depends_on=("anmeldung",), position=1),
        StepSpec("anmeldung", depends_on=("confirmation",), position=2),
        StepSpec("confirmation", position=3),
    ]
    assert [s.slug for s in order_steps(steps)] == ["confirmation", "anmeldung", "tax-id"]


def test_independent_steps_keep_position_order():
    steps = [StepSpec("b", position=2), StepSpec("a", position=1), StepSpec("c", position=3)]
    assert [s.slug for s in order_steps(steps)] == ["a", "b", "c"]


def test_dependency_on_missing_step_is_ignored():
    steps = [StepSpec("payout", depends_on=("not-applicable",))]
    assert [s.slug for s in order_steps(steps)] == ["payout"]


def test_cycle_is_detected():
    steps = [StepSpec("a", depends_on=("b",)), StepSpec("b", depends_on=("a",)), StepSpec("c")]
    with pytest.raises(CycleError) as exc:
        order_steps(steps)
    assert exc.value.slugs == ["a", "b"]


# ----------------------------------------------------------- DeadlineCalculator
def test_anmeldung_deadline_is_move_in_plus_14_days():
    """US05 acceptance criterion: move-in 1 March -> Anmeldung due 15 March."""
    step = StepSpec("anmeldung", anchor=DeadlineAnchor.MOVE_IN, offset_days=14, kind=DeadlineKind.LEGAL)
    assert compute_deadline(step, profile()) == date(2027, 3, 15)


def test_negative_offset_before_visa_expiry():
    step = StepSpec("permit", anchor=DeadlineAnchor.VISA_EXPIRY, offset_days=-42)
    assert compute_deadline(step, profile(visa_expiry=date(2027, 6, 30))) == date(2027, 5, 19)


def test_no_deadline_without_anchor_date():
    step = StepSpec("anmeldung", anchor=DeadlineAnchor.MOVE_IN, offset_days=14)
    assert compute_deadline(step, profile(move_in_date=None)) is None
    assert compute_deadline(StepSpec("x"), profile()) is None


# ------------------------------------------------------------- build_roadmap
STEPS = [
    StepSpec("confirmation", anchor=DeadlineAnchor.MOVE_IN, offset_days=7, position=1),
    StepSpec(
        "anmeldung",
        depends_on=("confirmation",),
        anchor=DeadlineAnchor.MOVE_IN,
        offset_days=14,
        kind=DeadlineKind.LEGAL,
        position=2,
    ),
    StepSpec("bank", anchor=DeadlineAnchor.ARRIVAL, offset_days=2, position=3),
]


def statuses(done=frozenset(), today=TODAY, **kw):
    return {p.slug: p for p in build_roadmap(STEPS, profile(**kw), set(done), today)}


def test_blocked_until_dependency_done():
    plan = statuses()
    assert plan["anmeldung"].status == StepStatus.BLOCKED
    assert plan["anmeldung"].blocked_by == ("confirmation",)
    assert statuses(done={"confirmation"})["anmeldung"].status == StepStatus.OPEN  # due 15 March, 10 days left


def test_overdue_and_due_soon_and_done():
    plan = statuses()
    assert plan["bank"].status == StepStatus.OVERDUE  # due 3 March, today 5 March
    assert plan["confirmation"].status == StepStatus.DUE_SOON  # due 8 March
    assert statuses(done={"bank"})["bank"].status == StepStatus.DONE


def test_open_when_deadline_far_away():
    plan = statuses(done={"confirmation"}, today=date(2027, 2, 1))
    assert plan["anmeldung"].status == StepStatus.OPEN


def test_legal_kind_is_reported_only_with_a_date():
    plan = statuses()
    assert plan["anmeldung"].kind == DeadlineKind.LEGAL
    assert statuses(move_in_date=None)["anmeldung"].kind is None
