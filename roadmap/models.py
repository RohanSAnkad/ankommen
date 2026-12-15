"""Progress of a user on steps and documents (US07).

The roadmap itself is not stored: it is computed from the profile and the
catalogue on every request. Progress is stored per step and per document,
so a changed profile recalculates the plan but keeps the ticks (US10).
"""

from django.conf import settings
from django.db import models

from catalog.models import Document, Step


class StepProgress(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="step_progress")
    step = models.ForeignKey(Step, on_delete=models.CASCADE, related_name="progress")
    done_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "step"], name="unique_step_progress")]

    def __str__(self) -> str:
        return f"{self.user} finished {self.step}"


class DocumentCheck(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="document_checks")
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="checks")
    checked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "document"], name="unique_document_check")]

    def __str__(self) -> str:
        return f"{self.user} has {self.document}"
