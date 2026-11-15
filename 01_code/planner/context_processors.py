from django.utils import timezone

from planner import clock


def todos(request):
    """Number of open confirmations for the "Track goals" badge in the navigation (no optimizer run)."""
    user = getattr(request, "user", None)
    if not user or not user.is_authenticated:
        return {}
    from planner import tracking

    return {"todo_count": tracking.todo_count(user, clock.today()), "sim_today": clock.today(),
            "sim_active": clock.offset_days() != 0}
