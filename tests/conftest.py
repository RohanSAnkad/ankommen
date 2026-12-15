from datetime import date

import pytest
from django.core.management import call_command


@pytest.fixture
def catalog(db):
    """The real Berlin catalogue, as loaded in production."""
    call_command("seed_catalog", verbosity=0)


@pytest.fixture
def user(db, django_user_model):
    return django_user_model.objects.create_user(
        username="priya@example.org", email="priya@example.org", password="Correct-Horse-42"
    )


@pytest.fixture
def make_profile(user):
    from profiles.models import Profile

    def _make(**overrides):
        data = dict(
            user=user,
            arrival_date=date(2027, 3, 1),
            move_in_date=date(2027, 3, 1),
            citizenship="non_eu",
            purpose="study",
            visa_expiry=date(2027, 6, 30),
            has_blocked_account=True,
        )
        data.update(overrides)
        return Profile.objects.create(**data)

    return _make


@pytest.fixture
def logged_in(client, user):
    client.force_login(user)
    return client
