"""Checks over the real seed data (NF5, O2, R6)."""

from datetime import date

import pytest
from django.core.management import call_command

from catalog.models import Document, Step, load_specs
from domain import NewcomerProfile, applicable_steps, order_steps

pytestmark = pytest.mark.django_db


def test_at_least_twelve_steps_with_sources(catalog):
    steps = list(Step.objects.all())
    assert len(steps) >= 12
    for step in steps:
        assert step.source_url.startswith("https://"), step.slug
        assert step.last_verified is not None, step.slug
        assert step.summary and step.description, step.slug


def test_catalogue_has_no_dependency_cycle(catalog):
    specs, _ = load_specs()
    assert len(order_steps(specs)) == len(specs)


def test_anmeldung_is_a_legal_14_day_deadline(catalog):
    step = Step.objects.get(slug="anmeldung")
    assert (step.deadline_anchor, step.deadline_offset_days, step.deadline_kind) == ("move_in", 14, "legal")


def test_every_profile_gets_a_non_empty_ordered_roadmap(catalog):
    specs, _ = load_specs()
    for citizenship in ("eu", "non_eu"):
        for purpose in ("study", "work", "other"):
            prof = NewcomerProfile(date(2027, 3, 1), citizenship, purpose, date(2027, 3, 1))
            plan = order_steps(applicable_steps(specs, prof))
            slugs = [s.slug for s in plan]
            assert "anmeldung" in slugs
            assert slugs.index("wohnungsgeberbestaetigung") < slugs.index("anmeldung")
            if citizenship == "eu":
                assert not any(s.startswith("residence-permit") for s in slugs)


def test_seed_is_idempotent_and_keeps_document_ticks(catalog, user):
    from roadmap.models import DocumentCheck

    doc = Document.objects.filter(step__slug="anmeldung").first()
    DocumentCheck.objects.create(user=user, document=doc)
    call_command("seed_catalog", verbosity=0)
    assert Step.objects.count() == len(load_specs()[0])
    assert DocumentCheck.objects.filter(user=user, document=doc).exists()
