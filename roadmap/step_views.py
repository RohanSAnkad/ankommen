"""Public pages of the step catalogue, personalised when signed in."""

from django.shortcuts import get_object_or_404, render

from catalog.models import Step

from .models import DocumentCheck
from .services import build_user_roadmap


def step_list(request):
    """Public overview of every step in the catalogue."""
    steps = Step.objects.select_related("authority").all()
    return render(request, "catalog/step_list.html", {"steps": steps})


def step_detail(request, slug):
    """Everything needed for one step (US06): authority, documents, cost, source."""
    step = get_object_or_404(Step.objects.select_related("authority"), slug=slug)
    checked_ids = set()
    if request.user.is_authenticated:
        checked_ids = set(
            DocumentCheck.objects.filter(user=request.user, document__step=step).values_list("document_id", flat=True)
        )
    plan_item = None
    if request.user.is_authenticated and hasattr(request.user, "profile"):
        for item in build_user_roadmap(request.user).items:
            if item.step.id == step.id:
                plan_item = item
                break
    return render(
        request,
        "catalog/step_detail.html",
        {
            "step": step,
            "documents": step.documents.all(),
            "checked_ids": checked_ids,
            "dependencies": step.depends_on.all(),
            "item": plan_item,
        },
    )
