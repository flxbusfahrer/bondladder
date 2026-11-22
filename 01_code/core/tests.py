from django.core.management import call_command
from django.test import TestCase

from accounts.models import Institution, User
from ads.models import Campaign, Offer


class CoreTests(TestCase):
    def test_healthz_identifies_app(self):
        self.assertEqual(self.client.get("/healthz").json()["app"], "zinstreppe")

    def test_seed_is_idempotent(self):
        call_command("seed", verbosity=0)
        counts = [m.objects.count() for m in (User, Institution, Offer, Campaign)]
        call_command("seed", verbosity=0)
        self.assertEqual([m.objects.count() for m in (User, Institution, Offer, Campaign)], counts)
        self.assertTrue(User.objects.get(username="demo_user").check_password("demo-user-pass"))

    def test_seeded_demo_page_shows_labelled_ads(self):
        call_command("seed", verbosity=0)
        self.client.force_login(User.objects.get(username="demo_user"))
        label = '<span class="ad-label">Anzeige · Sponsored</span>'
        self.assertContains(self.client.get("/plan/overview/"), label, count=1)
        self.assertContains(self.client.get("/strategy/plan/"), label, count=1)


class TranslationCoverageTests(TestCase):
    """Every text marked for translation has a German entry in locale_src/de.py, and German pages render."""

    @staticmethod
    def marked_texts():
        from core.i18n_catalog import marked_texts

        return {text for _, text in marked_texts()}

    def test_every_marked_text_has_a_german_entry(self):
        from locale_src.de import TRANSLATIONS

        missing = sorted(t for t in self.marked_texts() if t not in TRANSLATIONS)
        self.assertEqual(missing, [], f"{len(missing)} texts without German translation")

    def test_german_page_renders(self):
        from django.core.management import call_command

        call_command("compile_translations", verbosity=0)
        response = self.client.get("/", HTTP_ACCEPT_LANGUAGE="de", HTTP_HOST="localhost")
        self.assertContains(response, "So funktioniert")
        self.assertContains(response, '<html lang="de"')
        response = self.client.get("/", HTTP_ACCEPT_LANGUAGE="en", HTTP_HOST="localhost")
        self.assertContains(response, "How it works")


class LazyTextTests(TestCase):
    """core.texts: results are cached without the language, so their texts are translated only when shown."""

    @staticmethod
    def fake_german(msgid):
        """Stands in for the German catalog: marks every text looked up while German is active."""
        from django.utils import translation

        return "DE:" + msgid if (translation.get_language() or "").startswith("de") else msgid

    def test_text_is_translated_when_shown_not_when_built(self):
        import pickle
        from unittest import mock

        from core.texts import T, code_of, english, join_lazy

        t = join_lazy(" ", [T("Planned for %(month)s %(basis)s (not locked)", month="Jan 2027",
                              basis=T("at today's rates")), T("Promo %(rate)s %% for %(months)s months not counted",
                                                               rate="3.00", months="4")])
        t = pickle.loads(pickle.dumps(t))  # like the cache
        self.assertEqual(t, "Planned for Jan 2027 at today's rates (not locked) Promo 3.00 % for 4 months not counted")
        self.assertIn("Jan 2027", t)
        from django.utils import translation

        with mock.patch("core.texts.gettext", self.fake_german), translation.override("de"):
            self.assertTrue(str(t).startswith("DE:Planned for Jan 2027 DE:at today's rates"))
            self.assertEqual(english(T("Tax return needed")), "Tax return needed")
        self.assertEqual(code_of(T("Goal: %(goal)s", goal="Car")), "Goal: %(goal)s")

    def test_cached_ladder_renders_in_the_language_of_the_request(self):
        import pickle
        from unittest import mock

        from django.utils import translation

        from datetime import timedelta
        from decimal import Decimal

        from django.utils import timezone

        from planner import ladder_service
        from planner.models import Budget, Goal
        from products import loader

        loader.load()
        user = User.objects.create_user("lazy-ladder", password="x")
        today = timezone.localdate()
        Goal.objects.create(user=user, name="Master's", amount=Decimal("8000"), liquidity="locked", priority=1,
                            earliest_date=today + timedelta(days=700), target_date=today + timedelta(days=800))
        Goal.objects.create(user=user, name="Car", amount=Decimal("6000"), liquidity="semi_liquid", priority=3,
                            earliest_date=today + timedelta(days=1300), target_date=today + timedelta(days=1400))
        Budget.objects.create(user=user, monthly_savings=Decimal("300"), starting_capital=Decimal("20000"))
        with translation.override("en"):
            ladder = ladder_service.build_for(user, use_cache=False)
        self.assertIsNotNone(ladder)
        ladder = pickle.loads(pickle.dumps(ladder))  # the cache stores a pickled copy
        rung = ladder.rungs[0]
        texts = [item.label for item in ladder.calendar] + [b[1] for r in ladder.rungs for b in r.badges] \
            + [rung.why, rung.tranche.label] + list(ladder.warnings) + [row[1] for row in ladder.ledger]
        self.assertFalse(any(str(t).startswith("DE:") for t in texts))
        with mock.patch("core.texts.gettext", self.fake_german), translation.override("de"):
            self.assertTrue(all(str(t).startswith("DE:") for t in texts), [str(t) for t in texts][:5])

    def test_cash_event_label_is_rebuilt_in_the_readers_language(self):
        from datetime import date
        from decimal import Decimal
        from unittest import mock

        from planner.models import CashEvent, Goal, Holding

        user = User.objects.create_user("lazy", password="x")
        goal = Goal.objects.create(user=user, name="Car", amount=Decimal("1000"))
        holding = Holding.objects.create(user=user, type="bund", name="Bund 2030", issuer="Bund", account="ING",
                                         amount=Decimal("100"), rate_pa=Decimal("2"), start=date(2026, 1, 1),
                                         maturity=date(2030, 1, 1), payout=Decimal("110"))
        events = {
            CashEvent.Kind.CHECKIN: CashEvent(kind=CashEvent.Kind.CHECKIN, period=date(2026, 11, 1), label="x"),
            CashEvent.Kind.PURCHASE: CashEvent(kind=CashEvent.Kind.PURCHASE, holding=holding, label="x"),
            CashEvent.Kind.MATURITY: CashEvent(kind=CashEvent.Kind.MATURITY, holding=holding, label="x"),
            CashEvent.Kind.GOAL: CashEvent(kind=CashEvent.Kind.GOAL, goal=goal, label="x"),
        }
        self.assertEqual(events[CashEvent.Kind.CHECKIN].display_label, "Monthly saving Nov 2026")
        self.assertEqual(events[CashEvent.Kind.PURCHASE].display_label, "Bought: Bund 2030 (Bund)")
        self.assertEqual(events[CashEvent.Kind.MATURITY].display_label, "Paid out: Bund 2030 (Bund)")
        self.assertEqual(events[CashEvent.Kind.GOAL].display_label, "Goal: Car")
        from django.utils import translation

        with mock.patch("core.texts.gettext", self.fake_german), translation.override("de"):
            self.assertEqual(str(events[CashEvent.Kind.GOAL].display_label), "DE:Goal: Car")
        # Income/payment: the user's own label; a deleted holding: the stored English label.
        self.assertEqual(CashEvent(kind=CashEvent.Kind.INCOME, label="Bonus").display_label, "Bonus")
        self.assertEqual(CashEvent(kind=CashEvent.Kind.MATURITY, label="Paid out: old").display_label, "Paid out: old")

    def test_every_stored_etf_reason_is_recognised(self):
        import csv
        from pathlib import Path

        from django.conf import settings

        from core.texts import Joined, LazyText
        from products.texts import reason_text

        reasons = set()
        for path in (Path(settings.BASE_DIR).parent / "03_input" / "products").glob("*/etfs.csv"):
            with path.open(encoding="utf-8") as fh:
                reasons |= {row["eligibility_reason"] for row in csv.DictReader(fh) if row["eligibility_reason"]}
        self.assertTrue(reasons)
        for stored in reasons:
            text = reason_text(stored)
            parts = text.parts if isinstance(text, Joined) else [text]
            self.assertTrue(all(isinstance(p, LazyText) for p in parts), stored)
            self.assertEqual(text, stored)  # English output unchanged
