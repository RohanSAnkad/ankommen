from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import DeleteAccountForm, SignUpForm


def signup(request):
    """Create an account and continue with the profile (US01)."""
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("profile_edit")
    return render(request, "registration/signup.html", {"form": form})


@login_required
def delete_account(request):
    """Delete the user and, through cascades, all their data (US12, NF4)."""
    form = DeleteAccountForm(request.user, request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = request.user
        logout(request)
        user.delete()
        messages.success(request, "Your account and all your data were deleted.")
        return redirect("home")
    return render(request, "registration/delete_account.html", {"form": form})
