import random

from django.utils import timezone

from ads.models import AdEvent, Campaign


def serve(placement, today=None):
    """Pick one servable campaign for a slot and record an impression.

    Slots are non-exclusive: all active campaigns for a slot rotate randomly.
    """
    today = today or timezone.localdate()
    candidates = (
        Campaign.objects.with_stats()
        .select_related("offer__institution")
        .filter(placement=placement, status=Campaign.Status.ACTIVE, start_date__lte=today, end_date__gte=today)
    )
    servable = [c for c in candidates if not c.budget_exhausted()]
    if not servable:
        return None
    campaign = random.choice(servable)
    AdEvent.objects.create(campaign=campaign, type=AdEvent.Type.IMPRESSION)
    return campaign
