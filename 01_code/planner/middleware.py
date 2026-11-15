from planner import clock


class SimulatedDateMiddleware:
    """Applies the simulated date of this login (account menu → "Set date") to the planner's clock."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        days = request.session.get(clock.SESSION_KEY, 0) if getattr(request, "user", None) \
            and request.user.is_authenticated else 0
        token = clock.set_offset(days)
        try:
            return self.get_response(request)
        finally:
            clock.reset(token)
