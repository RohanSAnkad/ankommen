"""Newcomer profile (US02). Only the data the rules need is stored (NF4)."""

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from domain import NewcomerProfile


class Profile(models.Model):
    class Citizenship(models.TextChoices):
        EU = "eu", "EU, EEA or Swiss citizen"
        NON_EU = "non_eu", "Citizen of another country"

    class Purpose(models.TextChoices):
        STUDY = "study", "Studying"
        WORK = "work", "Working (employed)"
        OTHER = "other", "Other reason"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    arrival_date = models.DateField(help_text="The day you arrived (or will arrive) in Berlin.")
    move_in_date = models.DateField(
        null=True,
        blank=True,
        help_text="The day you move into your flat. Leave empty if you have no flat yet.",
    )
    citizenship = models.CharField(max_length=10, choices=Citizenship.choices)
    purpose = models.CharField(max_length=10, choices=Purpose.choices)
    visa_expiry = models.DateField(
        null=True,
        blank=True,
        help_text="Non-EU only: the date your current visa ends.",
    )
    has_blocked_account = models.BooleanField(
        default=False,
        help_text="You opened a blocked account (Sperrkonto) for your visa.",
    )
    has_foreign_licence = models.BooleanField(
        default=False,
        help_text="You hold a driving licence from a non-EU country and want to drive here.",
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"Profile of {self.user}"

    def clean(self):
        errors = {}
        if self.move_in_date and self.arrival_date and self.move_in_date < self.arrival_date:
            errors["move_in_date"] = "The move-in date cannot be before your arrival date."
        if self.citizenship == self.Citizenship.EU:
            self.visa_expiry = None
            self.has_blocked_account = False
            self.has_foreign_licence = False
        if errors:
            raise ValidationError(errors)

    def to_domain(self) -> NewcomerProfile:
        flags = set()
        if self.has_blocked_account:
            flags.add("has_blocked_account")
        if self.has_foreign_licence:
            flags.add("has_foreign_licence")
        return NewcomerProfile(
            arrival_date=self.arrival_date,
            move_in_date=self.move_in_date,
            citizenship=self.citizenship,
            purpose=self.purpose,
            visa_expiry=self.visa_expiry,
            flags=frozenset(flags),
        )
