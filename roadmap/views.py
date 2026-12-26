from django.contrib.auth.decorators import login_required
from django.db import connection
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from catalog.models import Document, Step
from domain import CycleError

from .models import DocumentCheck, StepProgress
from .services import build_example_roadmap, build_user_roadmap


def home(request):
    """Landing page; signed-in users go straight to their dashboard."""
    if request.user.is_authenticated:
        return redirect("dashboard")
    try:
        example = build_example_roadmap()
    except CycleError:
        example = None  # the page still works without the example
    steps = Step.objects.select_related("authority").all()
    return render(request, "roadmap/home.html", {"steps": steps, "example": example})


def health(request):
    """Liveness check used by Docker and the smoke test."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    return JsonResponse({"status": "ok"})


def _roadmap_or_setup(request):
    """The user's roadmap, or a redirect to the profile form if none exists."""
    if not hasattr(request.user, "profile"):
        return None, redirect("profile_edit")
    try:
        return build_user_roadmap(request.user), None
    except CycleError:
        return None, render(request, "roadmap/catalog_error.html", status=503)


@login_required
def dashboard(request):
    roadmap, response = _roadmap_or_setup(request)
    if response:
        return response
    return render(request, "roadmap/dashboard.html", {"roadmap": roadmap})


@login_required
def roadmap_list(request):
    roadmap, response = _roadmap_or_setup(request)
    if response:
        return response
    return render(request, "roadmap/roadmap.html", {"roadmap": roadmap})


def _item_for(request, step: Step):
    roadmap = build_user_roadmap(request.user)
    for item in roadmap.items:
        if item.step.id == step.id:
            return roadmap, item
    return roadmap, None


@login_required
@require_POST
def toggle_step(request, slug):
    """Mark a step as done or open again (US07). Returns a fragment for HTMX."""
    step = get_object_or_404(Step, slug=slug)
    if not hasattr(request.user, "profile"):
        return redirect("profile_edit")
    progress = StepProgress.objects.filter(user=request.user, step=step)
    if progress.exists():
        progress.delete()
    else:
        roadmap, item = _item_for(request, step)
        if item is None:
            return HttpResponse("This step is not part of your roadmap.", status=400)
        if item.plan.blocked_by:
            return HttpResponse("Finish the steps this one depends on first.", status=409)
        StepProgress.objects.create(user=request.user, step=step)
    if request.headers.get("HX-Request"):
        roadmap = build_user_roadmap(request.user)
        return render(request, "roadmap/_roadmap_body.html", {"roadmap": roadmap})
    return redirect(request.POST.get("next") or "roadmap")


@login_required
@require_POST
def toggle_document(request, pk):
    """Tick or untick one document of a step's checklist (US07)."""
    document = get_object_or_404(Document, pk=pk)
    check = DocumentCheck.objects.filter(user=request.user, document=document)
    if check.exists():
        check.delete()
        checked = False
    else:
        DocumentCheck.objects.create(user=request.user, document=document)
        checked = True
    if request.headers.get("HX-Request"):
        return render(request, "catalog/_document.html", {"doc": document, "checked": checked})
    return redirect(request.POST.get("next") or "step_detail", slug=document.step.slug)
