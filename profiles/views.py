from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import ProfileForm
from .models import Profile


@login_required
def profile_edit(request):
    """Create or change the newcomer profile (US02, US10)."""
    instance = Profile.objects.filter(user=request.user).first()
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=instance)
        if form.is_valid():
            profile = form.save(commit=False)
            profile.user = request.user
            profile.save()
            if instance:
                messages.success(request, "Profile saved. Your roadmap was recalculated and your ticks were kept.")
            else:
                messages.success(request, "Your personal roadmap is ready.")
            return redirect("dashboard")
    else:
        form = ProfileForm(instance=instance)
    return render(request, "profiles/profile_form.html", {"form": form, "is_new": instance is None})
