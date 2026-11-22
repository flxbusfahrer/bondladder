from django.conf import settings


def hosting(request):
    """Lets templates show hosted-demo parts (legal links, upload notice) only in the hosted copy."""
    return {"hosted": settings.PRODUCTION}
