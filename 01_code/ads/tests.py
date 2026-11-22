from datetime import date, timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import Institution, User
from ads.forms import CampaignForm
from ads.models import AdEvent, Campaign, Offer
from ads.services import serve


def make_offer(bank, **kwargs):
    fields = dict(
        name="Festgeld", product_type=Offer.ProductType.FIXED_DEPOSIT,
        rate_pa=Decimal("2.5"), term_months=12, target_url="https://example.com/offer",
    )
    fields.update(kwargs)
    return Offer.objects.create(institution=bank, **fields)


def make_campaign(offer, **kwargs):
    today = timezone.localdate()
    fields = dict(
        name="Campaign", placement=Campaign.Placement.LADDER_RESULTS_SIDEBAR,
        start_date=today - timedelta(days=1), end_date=today + timedelta(days=30),
        status=Campaign.Status.ACTIVE, pricing=Campaign.Pricing.CPC,
        cpc_price=Decimal("0.50"), budget=Decimal("1.00"), approved_at=timezone.now(),
    )
    fields.update(kwargs)
    return Campaign.objects.create(offer=offer, **fields)


class AdTestCase(TestCase):
    def setUp(self):
        self.bank_a = Institution.objects.create(name="Bank A")
        self.bank_b = Institution.objects.create(name="Bank B")
        self.user_a = User.objects.create_user("a", password="x", role=User.Role.ADVERTISER, institution=self.bank_a)
        self.user_b = User.objects.create_user("b", password="x", role=User.Role.ADVERTISER, institution=self.bank_b)
        self.consumer = User.objects.create_user("c", password="x")
        self.offer_a = make_offer(self.bank_a)
        self.offer_b = make_offer(self.bank_b)


class AccessTests(AdTestCase):
    def test_consumer_cannot_open_portal(self):
        self.client.force_login(self.consumer)
        self.assertEqual(self.client.get(reverse("ads:dashboard")).status_code, 403)

    def test_anonymous_redirected_to_login(self):
        response = self.client.get(reverse("ads:dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response["Location"])

    def test_advertiser_cannot_touch_other_banks_objects(self):
        campaign_b = make_campaign(self.offer_b, status=Campaign.Status.DRAFT)
        self.client.force_login(self.user_a)
        self.assertEqual(self.client.get(reverse("ads:campaign_edit", args=[campaign_b.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse("ads:offer_edit", args=[self.offer_b.pk])).status_code, 404)
        response = self.client.post(reverse("ads:campaign_action", args=[campaign_b.pk, "submit"]))
        self.assertEqual(response.status_code, 404)
        campaign_b.refresh_from_db()
        self.assertEqual(campaign_b.status, Campaign.Status.DRAFT)

    def test_campaign_form_only_offers_own_offers(self):
        form = CampaignForm(institution=self.bank_a)
        self.assertEqual(list(form.fields["offer"].queryset), [self.offer_a])

    def test_new_campaign_starts_as_draft(self):
        self.client.force_login(self.user_a)
        today = timezone.localdate()
        self.client.post(reverse("ads:campaign_create"), {
            "name": "New", "offer": self.offer_a.pk, "placement": Campaign.Placement.OFFERS_LIST_TOP,
            "start_date": today, "end_date": today + timedelta(days=7),
            "pricing": Campaign.Pricing.FLAT, "flat_fee_per_week": "100", "status": Campaign.Status.ACTIVE,
        })
        self.assertEqual(Campaign.objects.get(name="New").status, Campaign.Status.DRAFT)


class RedirectTests(AdTestCase):
    def test_non_http_target_url_rejected_on_save(self):
        for url in ["javascript:alert(1)", "ftp://example.com/x"]:
            offer = Offer(institution=self.bank_a, name="x", product_type=Offer.ProductType.BUND,
                          rate_pa=Decimal("2"), target_url=url)
            with self.assertRaises(ValidationError):
                offer.full_clean()

    def test_click_view_refuses_non_http_url_in_db(self):
        offer = make_offer(self.bank_a, target_url="ftp://example.com/x")  # bypasses validation
        campaign = make_campaign(offer)
        self.assertEqual(self.client.get(reverse("ads:click", args=[campaign.pk])).status_code, 404)

    def test_click_counts_and_redirects_to_stored_url(self):
        campaign = make_campaign(self.offer_a)
        response = self.client.get(reverse("ads:click", args=[campaign.pk]) + "?url=https://evil.example")
        self.assertEqual(response["Location"], "https://example.com/offer")
        self.assertEqual(campaign.click_count(), 1)
        self.client.get(reverse("ads:click", args=[campaign.pk]))  # same visitor again: not counted twice
        self.assertEqual(campaign.click_count(), 1)

    def test_click_on_draft_is_404(self):
        campaign = make_campaign(self.offer_a, status=Campaign.Status.DRAFT)
        self.assertEqual(self.client.get(reverse("ads:click", args=[campaign.pk])).status_code, 404)


class BillingTests(AdTestCase):
    def test_cpc_spend_capped_by_budget_and_stops_serving(self):
        campaign = make_campaign(self.offer_a, cpc_price=Decimal("0.50"), budget=Decimal("1.00"))
        AdEvent.objects.create(campaign=campaign, type=AdEvent.Type.CLICK)
        self.assertEqual(campaign.spend(), Decimal("0.50"))
        self.assertTrue(campaign.is_servable())
        for _ in range(2):
            AdEvent.objects.create(campaign=campaign, type=AdEvent.Type.CLICK)
        self.assertEqual(campaign.spend(), Decimal("1.00"))
        self.assertTrue(campaign.budget_exhausted())
        self.assertIsNone(serve(Campaign.Placement.LADDER_RESULTS_SIDEBAR))

    def test_flat_spend_is_weeks_times_fee_once_approved(self):
        campaign = make_campaign(
            self.offer_a, pricing=Campaign.Pricing.FLAT, flat_fee_per_week=Decimal("100"),
            cpc_price=None, budget=None, start_date=date(2026, 11, 2), end_date=date(2026, 11, 16),
        )
        self.assertEqual(campaign.weeks(), 3)  # 15 days -> 3 started weeks
        self.assertEqual(campaign.spend(), Decimal("300"))
        campaign.approved_at = None
        self.assertEqual(campaign.spend(), Decimal("0"))

    def test_pricing_validation(self):
        campaign = Campaign(offer=self.offer_a, name="x", placement=Campaign.Placement.OFFERS_LIST_TOP,
                            start_date=date(2026, 11, 2), end_date=date(2026, 11, 1), pricing=Campaign.Pricing.CPC)
        with self.assertRaises(ValidationError) as ctx:
            campaign.full_clean()
        self.assertEqual(set(ctx.exception.message_dict), {"end_date", "cpc_price", "budget"})


class ServingTests(AdTestCase):
    def test_rotation_only_serves_active_in_period(self):
        today = timezone.localdate()
        live_a = make_campaign(self.offer_a, budget=Decimal("100"))
        live_b = make_campaign(self.offer_b, budget=Decimal("100"))
        make_campaign(self.offer_a, status=Campaign.Status.PAUSED)
        make_campaign(self.offer_a, start_date=today + timedelta(days=5))
        served = {serve(Campaign.Placement.LADDER_RESULTS_SIDEBAR) for _ in range(40)}
        self.assertEqual(served, {live_a, live_b})
        self.assertEqual(AdEvent.objects.filter(type=AdEvent.Type.IMPRESSION).count(), 40)

    def test_status_transitions(self):
        campaign = make_campaign(self.offer_a, status=Campaign.Status.DRAFT, approved_at=None)
        with self.assertRaises(ValueError):
            campaign.approve()
        campaign.submit()
        campaign.approve()
        self.assertEqual(campaign.status, Campaign.Status.ACTIVE)
        self.assertIsNotNone(campaign.approved_at)
        self.assertTrue(self.offer_a.is_locked())
