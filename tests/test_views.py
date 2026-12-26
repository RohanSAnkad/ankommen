"""Integration tests through the Django test client (US01-US12)."""

from datetime import date, timedelta

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from catalog.models import Document, Step
from profiles.models import Profile
from roadmap.models import DocumentCheck, StepProgress

pytestmark = pytest.mark.django_db


# ------------------------------------------------------------------ US01 accounts
def test_signup_logs_in_and_asks_for_profile(client):
    response = client.post(
        reverse("signup"),
        {"email": "Marco@Example.org", "password1": "Tram-Linie-M10x", "password2": "Tram-Linie-M10x"},
    )
    assert response.status_code == 302 and response.url == reverse("profile_edit")
    user = get_user_model().objects.get()
    assert user.username == "marco@example.org"


def test_signup_rejects_duplicate_email(client, user):
    response = client.post(
        reverse("signup"),
        {"email": "PRIYA@example.org", "password1": "Tram-Linie-M10x", "password2": "Tram-Linie-M10x"},
    )
    assert response.status_code == 200
    assert "already exists" in response.content.decode()


def test_login_with_email(client, user):
    response = client.post(reverse("login"), {"username": "priya@example.org", "password": "Correct-Horse-42"})
    assert response.status_code == 302


def test_pages_need_login(client):
    for name in ("dashboard", "roadmap", "profile_edit", "calendar_download"):
        response = client.get(reverse(name))
        assert response.status_code == 302 and reverse("login") in response.url


# ------------------------------------------------------------------ US02 profile
def test_profile_creation_redirects_to_dashboard(logged_in, catalog):
    response = logged_in.post(
        reverse("profile_edit"),
        {
            "arrival_date": "2027-03-01",
            "move_in_date": "2027-03-01",
            "citizenship": "eu",
            "purpose": "work",
        },
    )
    assert response.status_code == 302 and response.url == reverse("dashboard")
    assert Profile.objects.get().purpose == "work"


def test_profile_rejects_move_in_before_arrival(logged_in):
    response = logged_in.post(
        reverse("profile_edit"),
        {
            "arrival_date": "2027-03-10",
            "move_in_date": "2027-03-01",
            "citizenship": "eu",
            "purpose": "work",
        },
    )
    assert response.status_code == 200
    assert "cannot be before" in response.content.decode()


def test_eu_profile_drops_non_eu_fields(logged_in):
    logged_in.post(
        reverse("profile_edit"),
        {
            "arrival_date": "2027-03-01",
            "citizenship": "eu",
            "purpose": "study",
            "visa_expiry": "2027-06-01",
            "has_blocked_account": "on",
        },
    )
    profile = Profile.objects.get()
    assert profile.visa_expiry is None and not profile.has_blocked_account


def test_without_profile_dashboard_redirects_to_profile(logged_in, catalog):
    assert logged_in.get(reverse("dashboard")).url == reverse("profile_edit")


# ------------------------------------------------------------ US03-US06 roadmap
def test_roadmap_shows_only_applicable_steps(logged_in, catalog, make_profile):
    make_profile(citizenship="eu", purpose="work", visa_expiry=None, has_blocked_account=False)
    body = logged_in.get(reverse("roadmap")).content.decode()
    assert "Register your address (Anmeldung)" in body
    assert "Apply for your residence permit" not in body
    assert "Give your employer your payroll data" in body


def test_roadmap_marks_blocked_steps(logged_in, catalog, make_profile):
    make_profile()
    body = logged_in.get(reverse("roadmap")).content.decode()
    assert "Waiting for earlier steps" in body
    assert "First finish:" in body


def test_step_detail_shows_source_documents_and_cost(client, catalog):
    body = client.get(reverse("step_detail", args=["anmeldung"])).content.decode()
    assert "https://service.berlin.de/dienstleistung/120686/" in body
    assert "Wohnungsgeberbestätigung" in body
    assert "Free" in body


def test_public_step_list(client, catalog):
    response = client.get(reverse("step_list"))
    assert response.status_code == 200
    assert response.content.decode().count('class="catalog-row"') == Step.objects.count()


# ------------------------------------------------------------------- US07 progress
def test_mark_step_done_and_undo(logged_in, catalog, make_profile, user):
    make_profile()
    url = reverse("toggle_step", args=["book-buergeramt-appointment"])
    logged_in.post(url)
    assert StepProgress.objects.filter(user=user, step__slug="book-buergeramt-appointment").exists()
    logged_in.post(url)
    assert not StepProgress.objects.filter(user=user).exists()


def test_blocked_step_cannot_be_marked_done(logged_in, catalog, make_profile):
    make_profile()
    response = logged_in.post(reverse("toggle_step", args=["anmeldung"]))
    assert response.status_code == 409


def test_step_outside_roadmap_cannot_be_marked(logged_in, catalog, make_profile):
    make_profile(citizenship="eu", purpose="study", visa_expiry=None, has_blocked_account=False)
    response = logged_in.post(reverse("toggle_step", args=["residence-permit-study"]))
    assert response.status_code == 400


def test_htmx_toggle_returns_fragment(logged_in, catalog, make_profile):
    make_profile()
    response = logged_in.post(reverse("toggle_step", args=["bank-account"]), HTTP_HX_REQUEST="true")
    body = response.content.decode()
    assert response.status_code == 200 and "<html" not in body and "steps done" in body


def test_toggle_document(logged_in, catalog, make_profile, user):
    make_profile()
    doc = Document.objects.filter(step__slug="anmeldung").first()
    logged_in.post(reverse("toggle_document", args=[doc.pk]), HTTP_HX_REQUEST="true")
    assert DocumentCheck.objects.filter(user=user, document=doc).exists()
    logged_in.post(reverse("toggle_document", args=[doc.pk]))
    assert not DocumentCheck.objects.filter(user=user, document=doc).exists()


# ------------------------------------------------------------- US08 dashboard
def test_dashboard_lists_next_actions_and_dates(logged_in, catalog, make_profile):
    make_profile()
    body = logged_in.get(reverse("dashboard")).content.decode()
    assert "Next actions" in body and "Upcoming dates" in body
    assert "0 of 10 steps done" in body.replace("<strong>", "").replace("</strong>", "")


# -------------------------------------------------------------- US10 profile change
def test_profile_change_recalculates_and_keeps_progress(logged_in, catalog, make_profile, user):
    make_profile()
    StepProgress.objects.create(user=user, step=Step.objects.get(slug="bank-account"))
    logged_in.post(
        reverse("profile_edit"),
        {
            "arrival_date": "2027-03-01",
            "move_in_date": "2027-03-01",
            "citizenship": "non_eu",
            "purpose": "work",
            "visa_expiry": "2027-06-30",
        },
    )
    body = logged_in.get(reverse("roadmap")).content.decode()
    assert "residence permit for employment" in body and "residence permit for study" not in body
    assert StepProgress.objects.filter(user=user, step__slug="bank-account").exists()


# ------------------------------------------------------------- US09 calendar
def test_calendar_export(logged_in, catalog, make_profile):
    move_in = date.today() + timedelta(days=3)
    make_profile(arrival_date=move_in, move_in_date=move_in)
    response = logged_in.get(reverse("calendar_download"))
    assert response["Content-Type"].startswith("text/calendar")
    text = response.content.decode()
    assert text.startswith("BEGIN:VCALENDAR\r\n") and text.endswith("END:VCALENDAR\r\n")
    due = move_in + timedelta(days=14)
    assert f"DTSTART;VALUE=DATE:{due:%Y%m%d}" in text
    assert all(len(line.encode()) <= 75 for line in text.split("\r\n"))


# ------------------------------------------------------------ US12 delete account
def test_delete_account_removes_all_data(logged_in, catalog, make_profile, user):
    make_profile()
    StepProgress.objects.create(user=user, step=Step.objects.first())
    response = logged_in.post(reverse("delete_account"), {"password": "wrong"})
    assert response.status_code == 200 and get_user_model().objects.exists()
    response = logged_in.post(reverse("delete_account"), {"password": "Correct-Horse-42"})
    assert response.status_code == 302
    assert not get_user_model().objects.exists()
    assert not Profile.objects.exists() and not StepProgress.objects.exists()


# ------------------------------------------------------------------ misc
def test_health_endpoint(client):
    assert client.get(reverse("health")).json() == {"status": "ok"}


def test_home_redirects_logged_in_user(logged_in):
    assert logged_in.get(reverse("home")).url == reverse("dashboard")


def test_home_shows_example_plan_and_catalogue(client, catalog):
    body = client.get(reverse("home")).content.decode()
    assert "Example plan" in body and "2 of 9 steps done" in body
    assert body.count('class="catalog-row"') == Step.objects.count()


def test_home_works_without_a_usable_catalogue(client, db, catalog):
    first, second = Step.objects.all()[:2]
    first.depends_on.add(second)
    second.depends_on.add(first)
    assert "Example plan" not in client.get(reverse("home")).content.decode()
    Step.objects.all().delete()
    assert client.get(reverse("home")).status_code == 200


def test_demo_user_command(db, catalog, monkeypatch):
    from django.core.management import call_command

    monkeypatch.setenv("DEMO_USER_EMAIL", "demo@example.org")
    monkeypatch.setenv("DEMO_USER_PASSWORD", "Demo-Pass-2027")
    call_command("create_demo_user", verbosity=0)
    user = get_user_model().objects.get(username="demo@example.org")
    assert user.check_password("Demo-Pass-2027") and user.profile.purpose == "study"
    assert StepProgress.objects.filter(user=user).count() == 2
