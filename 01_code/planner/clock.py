"""The planner's "today". Normally the real date; for testing the tracking, a user can simulate a later (or
earlier) date from the account menu. The shift is stored in the session and applies only to that login
(planner.middleware.SimulatedDateMiddleware). Everything that plans or tracks asks this module, not the system clock.
"""
import contextvars
from datetime import timedelta

from django.utils import timezone

SESSION_KEY = "sim_offset_days"
_offset = contextvars.ContextVar("sim_offset_days", default=0)


def offset_days():
    return _offset.get()


def today():
    return timezone.localdate() + timedelta(days=_offset.get())


def now():
    return timezone.now() + timedelta(days=_offset.get())


def set_offset(days):
    return _offset.set(int(days))


def reset(token):
    _offset.reset(token)
