"""Access gate of the hosted demo: one shared access code before any page.

Off when settings.SITE_ACCESS_CODE is empty (local use). The session stores an HMAC of the current code, not a
plain flag, so changing the code locks everyone out again. Only a short list of exact paths stays open: the gate
page itself, the legal pages, robots.txt and the cron endpoint (which checks its own secret).
"""
import hashlib
import hmac
from urllib.parse import urlencode

from django.conf import settings
from django.http import HttpResponseRedirect
from django.urls import reverse

SESSION_KEY = "access_gate"


def gate_token(code=None):
    code = settings.SITE_ACCESS_CODE if code is None else code
    return hmac.new(settings.SECRET_KEY.encode(), code.encode(), hashlib.sha256).hexdigest()


def gate_passed(request):
    return hmac.compare_digest(request.session.get(SESSION_KEY, ""), gate_token())


def open_paths():
    return {reverse("access_gate"), reverse("robots_txt"), reverse("privacy"), reverse("legal_notice"),
            reverse("cron_purge")}


class AccessGateMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if settings.SITE_ACCESS_CODE and request.path_info not in open_paths() and not gate_passed(request):
            target = reverse("access_gate")
            if request.method == "GET":
                target += "?" + urlencode({"next": request.get_full_path()})
            return HttpResponseRedirect(target)
        return self.get_response(request)
