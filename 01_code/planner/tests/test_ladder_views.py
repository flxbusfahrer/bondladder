from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from planner import ladder_service
from planner.models import Budget, Goal, LadderSettings, TaxProfile
from products import loader
from products.models import AffiliateLink, Broker, UserBroker

DISCLAIMER = "not investment advice and not tax advice"


def ladder_signature(ladder):
    return [(r.key, r.quote.id if r.quote else None, round(r.amount, 2), round(r.end_value, 2)) for r in ladder.rungs]


class LadderViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        loader.load()
        cls.user = User.objects.create_user("saver", password="pw-12345678")
        today = timezone.localdate()
        Goal.objects.create(user=cls.user, name="Buffer", amount=Decimal("2000"), liquidity="liquid", priority=1)
        Goal.objects.create(user=cls.user, name="Master's", amount=Decimal("8000"), liquidity="locked", priority=1,
                            earliest_date=today + timedelta(days=700), target_date=today + timedelta(days=800))
        Goal.objects.create(user=cls.user, name="Car", amount=Decimal("6000"), liquidity="semi_liquid", priority=3,
                            earliest_date=today + timedelta(days=1300), target_date=today + timedelta(days=1400))
        Budget.objects.create(user=cls.user, monthly_savings=Decimal("300"), starting_capital=Decimal("20000"))

    def setUp(self):
        self.client.force_login(self.user)

    def test_disclaimer_on_every_ladder_response(self):
        for _ in range(2):  # nothing is stored: it comes back every time
            response = self.client.get(reverse("planner:ladder"))
            self.assertContains(response, 'id="disclaimer"')
            self.assertContains(response, DISCLAIMER)
            self.assertContains(response, "certified financial adviser or tax adviser")
            self.assertContains(response, "<noscript>")

    def test_ladder_shows_rungs_tax_and_calendar(self):
        response = self.client.get(reverse("planner:ladder"))
        self.assertContains(response, "Your bond ladder")
        self.assertContains(response, 'data-flow="flow-g')  # one flow chart per goal
        self.assertContains(response, '<script id="flow-g', count=3)
        self.assertContains(response, "Table view")
        self.assertContains(response, "saver's allowance")
        self.assertContains(response, 'data-toggle="tax"')  # "Tax over the plan" opens the tax panel
        self.assertContains(response, "Cash-flow calendar")
        self.assertContains(response, "rates stay unchanged</strong>")
        self.assertContains(response, "nominal euros on the goal date")

    def test_settings_save_brokers_and_tax_profile(self):
        broker = Broker.objects.get(name="Trade Republic")
        data = {
            "s-min_rating": "A", "s-min_rung": "500", "s-new_account_hurdle": "10", "s-max_accounts": "",
            "s-share_class": "acc", "t-allowance": "2000.00", "t-used_elsewhere": "300", "t-mode": "standard",
            "t-personal_rate": "", "t-church_tax": "9",
            f"b{broker.pk}-has_account": "on", f"b{broker.pk}-current_fsa": "400",
        }
        response = self.client.post(reverse("planner:settings"), data)
        self.assertRedirects(response, reverse("planner:ladder"))
        s = LadderSettings.objects.get(user=self.user)
        self.assertEqual((s.min_rating, s.min_rung, s.share_class), ("A", Decimal("500"), "acc"))
        t = TaxProfile.objects.get(user=self.user)
        self.assertEqual((t.allowance, t.church_tax), (Decimal("2000"), 9))
        self.assertEqual(UserBroker.objects.get(user=self.user).current_fsa, Decimal("400"))
        prefs = ladder_service.preferences_for(self.user)
        self.assertEqual(prefs.my_brokers, frozenset({"Trade Republic"}))

    def test_personal_rate_mode_needs_a_rate(self):
        data = {"s-min_rating": "A-", "s-min_rung": "250", "s-new_account_hurdle": "25", "s-share_class": "any",
                "t-allowance": "1000.00", "t-used_elsewhere": "0", "t-mode": "personal_rate", "t-church_tax": "0"}
        response = self.client.post(reverse("planner:settings"), data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Enter your estimated personal rate")

    def test_brokers_are_per_user(self):
        other = User.objects.create_user("other", password="pw-12345678")
        UserBroker.objects.create(user=other, broker=Broker.objects.first())
        self.assertEqual(ladder_service.preferences_for(self.user).my_brokers, frozenset())

    def test_how_we_rank_is_public(self):
        self.client.logout()
        response = self.client.get(reverse("planner:how_we_rank"))
        self.assertContains(response, "never change the ranking")


class AffiliateNeutralityTests(TestCase):
    """Changing affiliate data must never change a ladder (plan §2)."""

    @classmethod
    def setUpTestData(cls):
        loader.load()
        cls.user = User.objects.create_user("neutral", password="pw-12345678")
        today = timezone.localdate()
        Goal.objects.create(user=cls.user, name="Trip", amount=Decimal("9000"), liquidity="locked", priority=1,
                            earliest_date=today + timedelta(days=900), target_date=today + timedelta(days=900))
        Budget.objects.create(user=cls.user, monthly_savings=Decimal("200"), starting_capital=Decimal("15000"))

    def test_links_do_not_change_the_ladder(self):
        before_ladder = ladder_service.build_for(self.user, use_cache=False)
        before = ladder_signature(before_ladder)
        keys = {"Raisin", "Check24", "Trade Republic", "Smartbroker+"}  # also products that were *not* chosen
        for rung in before_ladder.rungs:
            keys |= set(filter(None, (rung.quote and rung.quote.id, rung.option.account, rung.quote and rung.quote.isin)))
            keys |= {a.provider for a in rung.alternatives}
        for key in keys:
            AffiliateLink.objects.create(product_key=key, url="https://example.com/ref")
        after = ladder_service.build_for(self.user, use_cache=False)
        self.assertEqual(ladder_signature(after), before)
        alternatives = lambda l: [(a.label, round(a.after_tax, 2)) for r in l.rungs for a in r.alternatives]
        self.assertEqual(alternatives(after), alternatives(before_ladder))  # alternatives are neutral too
        self.assertTrue(ladder_service.affiliate_links(after))
