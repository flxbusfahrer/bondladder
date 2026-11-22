import hmac

from django.conf import settings
from django.contrib import messages
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

from core import middleware as gate

APP_ID = "zinstreppe"


def home(request):
    return render(request, "core/home.html")


def healthz(request):
    """Lets run.py recognise an already running instance of this app."""
    return JsonResponse({"app": APP_ID, "status": "ok"})


def styleguide(request):
    """Design preset reference: colours, type, buttons, cards, forms, ad slot."""
    return render(request, "core/styleguide.html")


@never_cache
def access_gate(request):
    """Hosted demo: ask for the shared access code (by POST only, never in the URL)."""
    if not settings.SITE_ACCESS_CODE:
        return redirect("home")
    next_url = request.POST.get("next") or request.GET.get("next") or "/"
    if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        next_url = "/"
    if request.method == "POST":
        entered = request.POST.get("code", "").strip()
        if hmac.compare_digest(gate.gate_token(entered), gate.gate_token()):
            request.session.cycle_key()
            request.session[gate.SESSION_KEY] = gate.gate_token()
            return redirect(next_url)
        messages.error(request, _("That access code is not right."))
    return render(request, "core/access_gate.html", {"next": next_url})


@require_GET
def robots_txt(request):
    return HttpResponse("User-agent: *\nDisallow: /\n", content_type="text/plain")


@never_cache
@require_GET
def cron_purge(request):
    """Daily Vercel Cron job: delete bank transactions older than 24 h. Needs "Authorization: Bearer <CRON_SECRET>"."""
    secret = settings.CRON_SECRET
    if not secret:
        raise Http404
    if not hmac.compare_digest(request.headers.get("Authorization", "").encode(), f"Bearer {secret}".encode()):
        return HttpResponse(status=401)
    from planner.models import ImportSession

    return JsonResponse({"deleted": ImportSession.purge_stale()})


def privacy(request):
    return render(request, "core/privacy.html", {"operator": _operator(), "hosted_until": settings.HOSTED_UNTIL})


def legal_notice(request):
    return render(request, "core/legal_notice.html", {"operator": _operator()})


def _operator():
    return {"name": settings.OPERATOR_NAME, "email": settings.OPERATOR_EMAIL, "address": settings.OPERATOR_ADDRESS}
