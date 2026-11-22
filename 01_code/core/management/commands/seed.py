"""Demo data. Idempotent: creates what's missing and never overwrites.

`manage.py seed --reset` wipes ALL data in the database and seeds fresh.
Dates are relative to the day of seeding, so campaigns stay active for ~3 months.

`--production` (hosted demo, used by prepare_production): banks, offers, campaigns and demo links only, no login
accounts. The README logins must never exist on a database reachable from the internet, so seeding them into a
non-SQLite database is refused.
"""
from datetime import timedelta
from decimal import Decimal

from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from django.utils import timezone

from accounts.models import Institution, User
from ads.models import Campaign, Offer
from planner.models import Budget, Goal, PlannedCashflow

# Local demo only. These logins are documented in the README.
DEMO_USERS = [
    # username, password, role, institution name, is_staff
    ("admin", "demo-admin-pass", User.Role.STAFF, None, True),
    ("demo_user", "demo-user-pass", User.Role.CONSUMER, None, False),  # has example goals and a budget
    ("demo_new", "demo-new-pass", User.Role.CONSUMER, None, False),  # starts empty: try "Get started"
    ("demo_bank", "demo-bank-pass", User.Role.ADVERTISER, "Musterbank AG", False),
    ("other_bank", "other-bank-pass", User.Role.ADVERTISER, "Beispielbank eG", False),
]

INSTITUTIONS = {
    "Musterbank AG": "Entschädigungseinrichtung deutscher Banken, €100k",
    "Beispielbank eG": "BVR Institutssicherung, €100k",
}


class Command(BaseCommand):
    help = "Create demo accounts, offers and campaigns (idempotent)."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Delete ALL data first, then seed.")
        parser.add_argument("--production", action="store_true",
                            help="Hosted demo: no demo logins (banks, offers and campaigns only).")

    @transaction.atomic
    def handle(self, *args, reset=False, production=False, **options):
        if not production and connection.vendor != "sqlite":
            raise CommandError("Refusing to create the README demo logins in a hosted database. "
                               "Use `seed --production` (or `prepare_production`).")
        if reset and production:
            raise CommandError("--reset is for the local demo only.")
        if reset:
            call_command("flush", interactive=False, verbosity=0)
        today = timezone.localdate()

        banks = {}
        for name, insurance in INSTITUTIONS.items():
            banks[name], _ = Institution.objects.get_or_create(name=name, defaults={"deposit_insurance": insurance})

        for username, password, role, bank, is_staff in [] if production else DEMO_USERS:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "role": role,
                    "institution": banks.get(bank),
                    "is_staff": is_staff,
                    "is_superuser": is_staff,
                },
            )
            if created:
                user.set_password(password)
                user.save()

        def offer(bank, name, **fields):
            obj, _ = Offer.objects.get_or_create(institution=banks[bank], name=name, defaults=fields)
            return obj

        festgeld = offer(
            "Musterbank AG", "Festgeld 24 Monate",
            product_type=Offer.ProductType.FIXED_DEPOSIT, rate_pa=Decimal("2.60"), term_months=24,
            min_amount=Decimal("1000"), target_url="https://example.com/musterbank/festgeld",
        )
        tagesgeld = offer(
            "Musterbank AG", "Tagesgeld Neukunden",
            product_type=Offer.ProductType.CALL_MONEY, rate_pa=Decimal("3.00"),
            promo_end=today + timedelta(days=120), target_url="https://example.com/musterbank/tagesgeld",
        )
        other = offer(
            "Beispielbank eG", "Festgeld 12 Monate",
            product_type=Offer.ProductType.FIXED_DEPOSIT, rate_pa=Decimal("2.40"), term_months=12,
            min_amount=Decimal("500"), target_url="https://example.com/beispielbank/festgeld",
        )

        approved = {"status": Campaign.Status.ACTIVE, "approved_at": timezone.now()}
        campaigns = [
            (festgeld, "Festgeld – ladder sidebar", dict(
                placement=Campaign.Placement.LADDER_RESULTS_SIDEBAR, pricing=Campaign.Pricing.CPC,
                cpc_price=Decimal("0.50"), budget=Decimal("200"),
                start_date=today - timedelta(days=7), end_date=today + timedelta(days=90), **approved)),
            (tagesgeld, "Tagesgeld – offers top", dict(
                placement=Campaign.Placement.OFFERS_LIST_TOP, pricing=Campaign.Pricing.FLAT,
                flat_fee_per_week=Decimal("150"),
                start_date=today, end_date=today + timedelta(days=90), **approved)),
            (other, "Beispielbank – ladder sidebar", dict(
                placement=Campaign.Placement.LADDER_RESULTS_SIDEBAR, pricing=Campaign.Pricing.CPC,
                cpc_price=Decimal("0.40"), budget=Decimal("100"),
                start_date=today, end_date=today + timedelta(days=90), **approved)),
            (festgeld, "Festgeld – spring draft", dict(
                placement=Campaign.Placement.OFFERS_LIST_TOP, pricing=Campaign.Pricing.CPC,
                cpc_price=Decimal("0.60"), budget=Decimal("300"),
                start_date=today + timedelta(days=30), end_date=today + timedelta(days=120))),
        ]
        for offer_obj, name, fields in campaigns:
            Campaign.objects.get_or_create(offer=offer_obj, name=name, defaults=fields)

        if not production:
            self._seed_plan(User.objects.get(username="demo_user"), today)
        self._seed_affiliate_links()

        if options["verbosity"]:
            self.stdout.write(self.style.SUCCESS("Demo data ready."))

    def _seed_affiliate_links(self):
        """Demo referral links (no real partner programme). Attached after ranking, never ranked on."""
        from products.models import AffiliateLink

        for key, url in [("Raisin", "https://www.raisin.com/de-de/"), ("Trade Republic", "https://traderepublic.com/de-de")]:
            AffiliateLink.objects.get_or_create(product_key=key, defaults={"url": url, "network": "demo (no real programme)"})

    def _seed_plan(self, user, today):
        if user.goals.exists():
            return
        L, P = Goal.Liquidity, Goal.Priority
        Goal.objects.bulk_create([
            Goal(user=user, name="Emergency buffer", amount=Decimal("2000"), liquidity=L.LIQUID, priority=P.ESSENTIAL),
            Goal(user=user, name="Master's degree", amount=Decimal("8000"), liquidity=L.LOCKED, priority=P.ESSENTIAL,
                 earliest_date=today + timedelta(days=670), target_date=today + timedelta(days=850)),
            Goal(user=user, name="Used car", amount=Decimal("6000"), liquidity=L.SEMI_LIQUID, priority=P.NICE,
                 earliest_date=today + timedelta(days=1280), target_date=today + timedelta(days=1460)),
        ])
        Budget.objects.get_or_create(user=user, defaults={"monthly_savings": Decimal("300"), "starting_capital": Decimal("3000")})
        christmas = today.replace(month=12, day=15)
        christmas = christmas if christmas >= today else christmas.replace(year=today.year + 1)
        PlannedCashflow.objects.bulk_create([
            PlannedCashflow(user=user, date=christmas, direction="in", amount=Decimal("800"), label="Christmas bonus"),
            PlannedCashflow(user=user, date=today + timedelta(days=240), direction="out", amount=Decimal("900"), label="Summer holiday"),
        ])
