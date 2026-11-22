from urllib.parse import urlparse

from django.contrib import messages
from django.http import Http404, HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import advertiser_required
from ads.forms import CampaignForm, OfferForm
from ads.models import AdEvent, Campaign, Offer


def _own_campaigns(request):
    return Campaign.objects.for_institution(request.user.institution)


def _own_offers(request):
    return Offer.objects.filter(institution=request.user.institution)


@advertiser_required
def dashboard(request):
    campaigns = list(_own_campaigns(request).with_stats().select_related("offer"))
    totals = {
        "impressions": sum(c.impression_count() for c in campaigns),
        "clicks": sum(c.click_count() for c in campaigns),
        "spend": sum((c.spend() for c in campaigns), 0),
    }
    return render(
        request,
        "ads/dashboard.html",
        {"campaigns": campaigns, "offers": _own_offers(request), "totals": totals},
    )


@advertiser_required
def offer_edit(request, pk=None):
    offer = get_object_or_404(_own_offers(request), pk=pk) if pk else Offer(institution=request.user.institution)
    if offer.pk and offer.is_locked():
        messages.error(request, "This offer has a campaign in review or running and can't be edited.")
        return redirect("ads:dashboard")
    form = OfferForm(request.POST or None, instance=offer)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Offer saved.")
        return redirect("ads:dashboard")
    return render(request, "ads/form.html", {"form": form, "title": "Edit offer" if pk else "New offer"})


@advertiser_required
def campaign_edit(request, pk=None):
    campaign = get_object_or_404(_own_campaigns(request), pk=pk) if pk else Campaign()
    if campaign.pk and campaign.status != Campaign.Status.DRAFT:
        messages.error(request, "Only draft campaigns can be edited.")
        return redirect("ads:dashboard")
    form = CampaignForm(request.POST or None, instance=campaign, institution=request.user.institution)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Campaign saved as draft. Submit it for review when ready.")
        return redirect("ads:dashboard")
    return render(request, "ads/form.html", {"form": form, "title": "Edit campaign" if pk else "New campaign"})


@advertiser_required
@require_POST
def campaign_action(request, pk, action):
    campaign = get_object_or_404(_own_campaigns(request), pk=pk)
    actions = {"submit": campaign.submit, "pause": campaign.pause, "resume": campaign.resume}
    if action not in actions:
        raise Http404
    try:
        actions[action]()
        messages.success(request, f"Campaign is now {campaign.get_status_display().lower()}.")
    except ValueError as e:
        messages.error(request, str(e))
    return redirect("ads:dashboard")


def click(request, pk):
    """Count a click, then redirect to the URL stored on the offer (never a request parameter)."""
    campaign = get_object_or_404(
        Campaign.objects.select_related("offer").exclude(status__in=[Campaign.Status.DRAFT, Campaign.Status.PENDING]),
        pk=pk,
    )
    url = campaign.offer.target_url
    if urlparse(url).scheme not in ("http", "https"):
        raise Http404
    # One click per visitor session and campaign: reloads, bots and link previews don't inflate the CPC spend.
    clicked = request.session.get("ad_clicks", [])
    if campaign.is_servable() and campaign.pk not in clicked:
        AdEvent.objects.create(campaign=campaign, type=AdEvent.Type.CLICK)
        request.session["ad_clicks"] = clicked + [campaign.pk]
    return HttpResponseRedirect(url)
