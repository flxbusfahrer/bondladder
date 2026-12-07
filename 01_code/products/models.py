"""Staff-curated product data (plan §1). Ad-blind: advertisers never write here.

Products are loaded from the CSV snapshot in 03_input/products/ by `manage.py load_products`.
Affiliate links live in their own table and are attached only after the ladder is built.
"""
from django.conf import settings
from django.core.validators import MinValueValidator, URLValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from planner import engine

http_url_validator = URLValidator(schemes=["http", "https"])
RATE = dict(max_digits=7, decimal_places=4, null=True, blank=True)
MONEY = dict(max_digits=14, decimal_places=2)


class Snapshot(models.Model):
    as_of = models.DateField()
    kind = models.CharField(max_length=10, help_text="full = local third-party data, demo = committed subset")
    content_hash = models.CharField(max_length=64, unique=True)
    row_count = models.PositiveIntegerField(default=0)
    report = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=False)
    loaded_at = models.DateTimeField(auto_now_add=True)
    estr = models.DecimalField("€STR (%)", **RATE)
    estr_date = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["-loaded_at"]

    def __str__(self):
        return f"{self.as_of} ({self.kind}{', active' if self.is_active else ''})"


class YieldCurve(models.Model):
    """A government yield curve of one snapshot (plan §5.4). DE-GOV now; other countries (e.g. US Treasuries,
    semi-annual coupons, SOFR as short rate) are one CSV and one loader entry more."""

    class QuoteType(models.TextChoices):
        PAR = "par", "Par yields"
        ZERO = "zero", "Zero-coupon yields"
        OIS = "ois", "€STR swap rates (money market < 1 year, annual-fixed swaps ≥ 1 year)"

    snapshot = models.ForeignKey(Snapshot, on_delete=models.CASCADE, related_name="curves")
    code = models.CharField(max_length=20)
    country = models.CharField(max_length=2)
    currency = models.CharField(max_length=3)
    name = models.CharField(max_length=120)
    source = models.CharField(max_length=300, blank=True)
    as_of = models.DateField()
    quote_type = models.CharField(max_length=4, choices=QuoteType.choices, default=QuoteType.PAR)
    coupon_frequency = models.PositiveSmallIntegerField(default=1, help_text="Coupons per year of the par yields")
    short_rate = models.DecimalField(**RATE, help_text="Overnight rate (%, ACT/360), the curve's short end")
    short_rate_name = models.CharField(max_length=20, blank=True)
    points = models.JSONField(default=list, help_text="[[years, yield %], ...]")

    class Meta:
        ordering = ["code"]
        constraints = [models.UniqueConstraint(fields=["snapshot", "code"], name="unique_curve_per_snapshot")]

    def __str__(self):
        return f"{self.name} ({self.as_of})"


class Product(models.Model):
    class Type(models.TextChoices):
        FIXED_DEPOSIT = engine.FIXED_DEPOSIT, _("Fixed deposit")
        CALL_MONEY = engine.CALL_MONEY, _("Call money")
        BUND = engine.BUND, _("German government bond")
        TM_ETF = engine.TM_ETF, _("Target-maturity ETF")
        MM_ETF = engine.MM_ETF, _("Money-market ETF")

    snapshot = models.ForeignKey(Snapshot, on_delete=models.CASCADE, related_name="products")
    product_id = models.CharField(max_length=60)
    type = models.CharField(max_length=20, choices=Type.choices)
    issuer = models.CharField(max_length=200)
    name = models.CharField(max_length=250)
    isin = models.CharField(max_length=12, blank=True)
    platform = models.CharField(max_length=60, blank=True, help_text="Bank, Raisin, Check24 or exchange")
    issuer_country = models.CharField(max_length=2, blank=True)
    deposit_insurance = models.CharField(max_length=80, blank=True)
    insurance_limit = models.DecimalField(**MONEY, null=True, blank=True)
    country_rating = models.CharField(max_length=5, blank=True)
    yield_pa = models.DecimalField("yield p.a. (%)", **RATE)
    yield_basis = models.CharField(max_length=12, default="fixed")  # fixed, ytm_issuer, ytm_market, estr_linked
    yield_as_of = models.DateField(null=True, blank=True)
    coupon_pa = models.DecimalField(**RATE)
    price = models.DecimalField("clean price", **RATE)
    term_months = models.PositiveSmallIntegerField(null=True, blank=True)
    maturity_date = models.DateField(null=True, blank=True)
    payouts_per_year = models.PositiveSmallIntegerField(default=1, help_text="0 = at maturity only")
    rate_basis = models.CharField(max_length=10, default="nominal", help_text="Quoted deposit rate: nominal or effective")
    day_count = models.CharField(max_length=10, default="ACT/365")
    accumulating = models.BooleanField(default=False)
    min_amount = models.DecimalField(**MONEY, default=0)
    max_amount = models.DecimalField(**MONEY, null=True, blank=True)
    promo_yield_pa = models.DecimalField(**RATE)
    promo_months = models.PositiveSmallIntegerField(null=True, blank=True)
    promo_until = models.DateField(null=True, blank=True, help_text="Bonus rate ends on this date (wins over promo months)")
    target_customer = models.CharField(max_length=10, default="all")  # all, new, new_money
    tax_auto = models.CharField(max_length=7, default="unknown")  # yes, no, unknown
    ter_pa = models.DecimalField(**RATE)
    fund_id = models.CharField(max_length=120, blank=True)
    replication = models.CharField(max_length=20, blank=True)
    avg_rating = models.CharField(max_length=5, blank=True)
    modified_duration = models.DecimalField(**RATE)
    eligible = models.BooleanField(default=True)
    eligibility_reason = models.CharField(max_length=200, blank=True)
    source = models.CharField(max_length=200, blank=True)
    source_url = models.URLField(max_length=500, blank=True)
    source_status = models.CharField(max_length=20, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["snapshot", "product_id"], name="unique_product_per_snapshot")]

    def __str__(self):
        return f"{self.issuer} – {self.name}"

    @property
    def eligibility_reason_text(self):
        """The stored English reason, translated when shown (products.texts)."""
        from products.texts import reason_text

        return reason_text(self.eligibility_reason)


class Broker(models.Model):
    name = models.CharField(max_length=80, unique=True)
    order_fee_fixed = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    order_fee_pct = models.DecimalField(max_digits=6, decimal_places=3, default=0)
    order_fee_min = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    order_fee_max = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    order_fee_free_from = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True,
                                              help_text="Order is free from this amount on (e.g. gettex ≥ €500)")
    custody_fee_month = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    min_bond_order = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    # Interest on cash held at the broker (offered by every broker; plan v2 Phase 0).
    cash_rate = models.DecimalField("cash interest p.a. (%)", max_digits=6, decimal_places=3, default=0)
    cash_rate_cap = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True,
                                        help_text="Interest only up to this balance")
    cash_payouts_per_year = models.PositiveSmallIntegerField(default=12)
    cash_tax_auto = models.BooleanField(default=True)
    cash_insurance = models.CharField(max_length=120, blank=True)
    verified = models.BooleanField(default=False)
    sample_fields = models.CharField(max_length=300, blank=True, help_text="Fields filled with sample values")
    notes = models.CharField(max_length=300, blank=True)
    locked = models.BooleanField(default=False, help_text="Edited in the admin panel: the CSV import leaves it alone")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class UserBroker(models.Model):
    """A broker the user already has an account at. Any number per user."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="brokers")
    broker = models.ForeignKey(Broker, on_delete=models.CASCADE)
    current_fsa = models.DecimalField(
        "exemption order set there (€)", max_digits=7, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(0)],
    )

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "broker"], name="unique_user_broker")]


class AffiliateLink(models.Model):
    """Referral link to a provider. Never read by the engine; attached after ranking (plan §2)."""

    product_key = models.CharField(
        max_length=200, help_text="Product ID, ISIN, platform (e.g. Raisin) or broker name"
    )
    url = models.URLField(max_length=500, validators=[http_url_validator])
    network = models.CharField(max_length=80, blank=True)
    active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.product_key} → {self.url}"
