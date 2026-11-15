from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def advertiser_required(view):
    """Login required, and the user must be an advertiser linked to an institution."""

    @wraps(view)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_advertiser:
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return wrapper



def superuser_required(view):
    """Login required, and the user must be a superuser (platform admin). Others get 403."""

    @wraps(view)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.is_superuser:
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return wrapper
