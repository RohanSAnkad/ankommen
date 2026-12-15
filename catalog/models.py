"""Catalogue of administrative steps, maintained by the content admin (US11)."""

from django.core.exceptions import ValidationError
from django.db import models

from domain import ANY, DeadlineAnchor, DeadlineKind, StepSpec


class Authority(models.Model):
    """An office or organisation where a step is done."""

    name = models.CharField(max_length=120, unique=True)
    website = models.URLField(blank=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "authorities"

    def __str__(self) -> str:
        return self.name


class Step(models.Model):
    """One administrative task, e.g. the Anmeldung, with its rules."""

    class Citizenship(models.TextChoices):
        ANY = ANY, "Everyone"
        EU = "eu", "EU/EEA/Swiss citizens only"
        NON_EU = "non_eu", "Non-EU citizens only"

    class Purpose(models.TextChoices):
        ANY = ANY, "Any purpose"
        STUDY = "study", "Study only"
        WORK = "work", "Work only"

    class Flag(models.TextChoices):
        NONE = "", "No extra condition"
        BLOCKED_ACCOUNT = "has_blocked_account", "Has a blocked account (Sperrkonto)"
        FOREIGN_LICENCE = "has_foreign_licence", "Has a non-EU driving licence"

    slug = models.SlugField(max_length=60, unique=True)
    title = models.CharField(max_length=140)
    summary = models.CharField(max_length=240, help_text="One sentence shown in the roadmap.")
    description = models.TextField(help_text="What to do, in plain English.")
    authority = models.ForeignKey(Authority, on_delete=models.PROTECT, related_name="steps")
    cost = models.CharField(max_length=140, default="Free")
    tips = models.TextField(blank=True)

    citizenship = models.CharField(max_length=10, choices=Citizenship.choices, default=Citizenship.ANY)
    purpose = models.CharField(max_length=10, choices=Purpose.choices, default=Purpose.ANY)
    required_flag = models.CharField(max_length=40, choices=Flag.choices, default=Flag.NONE, blank=True)
    depends_on = models.ManyToManyField(
        "self",
        symmetrical=False,
        blank=True,
        related_name="dependants",
        help_text="Steps that must be done before this one.",
    )

    deadline_anchor = models.CharField(
        max_length=15,
        choices=[(a.value, a.value.replace("_", " ")) for a in DeadlineAnchor],
        default=DeadlineAnchor.NONE.value,
    )
    deadline_offset_days = models.IntegerField(default=0)
    deadline_kind = models.CharField(
        max_length=12,
        choices=[(k.value, k.value) for k in DeadlineKind],
        default=DeadlineKind.RECOMMENDED.value,
    )
    deadline_note = models.CharField(max_length=240, blank=True)

    source_url = models.URLField(help_text="Official page this step is based on (NF5).")
    last_verified = models.DateField(help_text="Date the content was last checked against the source.")
    position = models.PositiveIntegerField(default=100)

    class Meta:
        ordering = ["position", "title"]

    def __str__(self) -> str:
        return self.title

    def clean(self):
        if self.deadline_anchor == DeadlineAnchor.NONE.value and self.deadline_offset_days:
            raise ValidationError({"deadline_offset_days": "An offset needs a deadline anchor."})

    def to_spec(self, dependency_slugs: tuple[str, ...]) -> StepSpec:
        """Translate the database row into the domain value object."""
        return StepSpec(
            slug=self.slug,
            citizenship=self.citizenship,
            purpose=self.purpose,
            required_flags=frozenset([self.required_flag]) if self.required_flag else frozenset(),
            depends_on=dependency_slugs,
            anchor=DeadlineAnchor(self.deadline_anchor),
            offset_days=self.deadline_offset_days,
            kind=DeadlineKind(self.deadline_kind),
            position=self.position,
        )


class Document(models.Model):
    """Something the user has to bring or prepare for a step."""

    step = models.ForeignKey(Step, on_delete=models.CASCADE, related_name="documents")
    name = models.CharField(max_length=160)
    note = models.CharField(max_length=240, blank=True)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]

    def __str__(self) -> str:
        return self.name


def load_specs() -> tuple[list[StepSpec], dict[str, Step]]:
    """All catalogue steps as domain specs, plus the rows by slug."""
    rows = list(Step.objects.prefetch_related("depends_on").select_related("authority"))
    specs = [row.to_spec(tuple(d.slug for d in row.depends_on.all())) for row in rows]
    return specs, {row.slug: row for row in rows}
