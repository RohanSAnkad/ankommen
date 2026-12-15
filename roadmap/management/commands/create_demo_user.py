"""Create the demo account used by reviewers (credentials from the environment).

Creates a non-EU master's student profile with a little progress, so the
roadmap, deadlines and dashboard can be seen immediately after login.
"""

import os
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from catalog.models import Step
from profiles.models import Profile
from roadmap.models import DocumentCheck, StepProgress


class Command(BaseCommand):
    help = "Create or reset the demo user from DEMO_USER_EMAIL and DEMO_USER_PASSWORD."

    def handle(self, *args, **options):
        email = os.environ.get("DEMO_USER_EMAIL")
        password = os.environ.get("DEMO_USER_PASSWORD")
        if not email or not password:
            raise CommandError("Set DEMO_USER_EMAIL and DEMO_USER_PASSWORD to create the demo user.")

        User = get_user_model()
        user, _ = User.objects.get_or_create(username=email, defaults={"email": email})
        user.set_password(password)
        user.save()

        today = timezone.localdate()
        Profile.objects.update_or_create(
            user=user,
            defaults={
                "arrival_date": today - timedelta(days=10),
                "move_in_date": today - timedelta(days=8),
                "citizenship": Profile.Citizenship.NON_EU,
                "purpose": Profile.Purpose.STUDY,
                "visa_expiry": today + timedelta(days=75),
                "has_blocked_account": True,
                "has_foreign_licence": False,
            },
        )
        StepProgress.objects.filter(user=user).delete()
        DocumentCheck.objects.filter(user=user).delete()
        for slug in ("book-buergeramt-appointment", "wohnungsgeberbestaetigung"):
            step = Step.objects.filter(slug=slug).first()
            if step:
                StepProgress.objects.create(user=user, step=step)
        anmeldung = Step.objects.filter(slug="anmeldung").first()
        if anmeldung:
            for doc in anmeldung.documents.all()[:2]:
                DocumentCheck.objects.create(user=user, document=doc)
        self.stdout.write(self.style.SUCCESS(f"Demo user ready: {email}"))
