from django.conf import settings
from django.middleware.csrf import get_token
from django.urls import reverse
from django.utils.translation import gettext as _

from core.tour import KEYS, PAGES, TOURS, WELCOME


def hosting(request):
    """Lets templates show hosted-demo parts (legal links, upload notice) only in the hosted copy."""
    return {"hosted": settings.PRODUCTION}


def tour(request):
    """Data for the guided tour (core/tour.py): the welcome tour plus the tour of the current page, translated
    now, and which ones this user has already seen. Consumers only; GET only (a form re-display shouldn't start it)."""
    user = getattr(request, "user", None)
    if user is None or not user.is_authenticated or user.role != user.Role.CONSUMER:
        return {}
    match = getattr(request, "resolver_match", None)
    page = PAGES.get(match.view_name) if match else None
    seen = [k for k in user.tours_seen if k in KEYS]
    keys = [WELCOME] + ([page] if page else [])
    autostart = [k for k in keys if k not in seen] if request.method == "GET" else []
    data = {
        "page": page, "seen": seen, "autostart": autostart, "csrf": get_token(request), "url": reverse("tour_seen"),
        "tours": {k: [{"target": s["target"], "title": str(s["title"]), "text": str(s["text"])} for s in TOURS[k]]
                  for k in keys},
        "labels": {"next": str(_("Next")), "back": str(_("Back")), "done": str(_("Done")), "skip": str(_("Skip tour")),
                   "step": str(_("Step {n} of {total}"))},
    }
    return {"tour_data": data, "tour_page": page}
