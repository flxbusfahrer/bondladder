from django import forms
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseBadRequest, JsonResponse
from django.shortcuts import redirect, render
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST
from django.utils.translation import gettext_lazy

from accounts.forms import SignupForm
from core.tour import KEYS


def signup(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = SignupForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("planner:start")
    return render(request, "accounts/signup.html", {"form": form})


class DeleteAccountForm(forms.Form):
    password = forms.CharField(label=gettext_lazy("Your password"), widget=forms.PasswordInput)

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_password(self):
        if not self.user.check_password(self.cleaned_data["password"]):
            raise forms.ValidationError(_("That password is not right."))
        return self.cleaned_data["password"]


@login_required
def delete_account(request):
    """Self-service: delete the account and everything stored for it (goals, budget, bank data, investments...)."""
    user = request.user
    if user.is_superuser:
        messages.error(request, _("Admin accounts can't be deleted here."))
        return redirect("home")
    form = DeleteAccountForm(request.POST or None, user=user)
    if request.method == "POST" and form.is_valid():
        logout(request)
        user.delete()  # every personal record is linked with on_delete=CASCADE
        messages.success(request, _("Your account and all its data have been deleted."))
        return redirect("home")
    return render(request, "accounts/delete_account.html", {"form": form})


@login_required
@require_POST
def tour_seen(request):
    """The user finished or skipped a guided tour: remember it so it doesn't start again by itself."""
    key = request.POST.get("key", "")
    if key not in KEYS:
        return HttpResponseBadRequest("unknown tour")
    user = request.user
    if key not in user.tours_seen:
        user.tours_seen = [*user.tours_seen, key]
        user.save(update_fields=["tours_seen"])
    return JsonResponse({"ok": True})
