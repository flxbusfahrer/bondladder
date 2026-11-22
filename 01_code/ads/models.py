import math
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator, URLValidator
from django.db import models
from django.db.models import Count, Q
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from accounts.models import Institution

http_url_validator = URLValidator(schemes=["http", "https"])


class Offer(models.Model):
    """A fixed-income product an institution advertises.

    Advertiser-entered data. It is shown only in labelled ad slots and must
    never feed the ladder engine, which uses staff-curated rate snapshots.
    """

    class ProductType(models.TextChoices):
        FIXED_DEPOSIT = "fixed_deposit", _("Fixed deposit (Festgeld)")
        CALL_MONEY = "call_money", _("Call money (Tagesgeld)")
        BUND = "bund", _("German government bond (Bund)")
        TARGET_MATURITY_ETF = "tm_etf", _("Target-maturity bond ETF")

    institution = models.ForeignKey(Institution, on_delete=models.CASCADE, related_name="offers")
    name = models.CharField(max_length=200)
    product_type = models.CharField(max_length=20, choices=ProductType.choices)
    rate_pa = models.DecimalField(
        "rate p.a. (%)",
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0")), MaxValueValidator(Decimal("20"))],
    )
    term_months = models.PositiveIntegerField(null=True, blank=True, help_text="Empty for call money")
    min_amount = models.DecimalField("minimum amount (€)", max_digits=12, decimal_places=2, default=0)
    promo_end = models.DateField(null=True, blank=True, help_text="End of a promotional rate, if any")
    target_url = models.URLField(max_length=500, validators=[http_url_validator])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["institution__name", "name"]

    def __str__(self):
        return f"{self.institution} – {self.name}"

    def is_locked(self):
        """Offers in review or running can't be changed (that would bypass the review)."""
        return self.campaigns.filter(
            status__in=[Campaign.Status.PENDING, Campaign.Status.ACTIVE, Campaign.Status.PAUSED]
        ).exists()


class CampaignQuerySet(models.QuerySet):
    def with_stats(self):
        return self.annotate(
            n_impressions=Count("events", filter=Q(events__type=AdEvent.Type.IMPRESSION)),
            n_clicks=Count("events", filter=Q(events__type=AdEvent.Type.CLICK)),
        )

    def for_institution(self, institution):
        return self.filter(offer__institution=institution)


class Campaign(models.Model):
    class Placement(models.TextChoices):
        LADDER_RESULTS_SIDEBAR = "ladder_results_sidebar", "Ladder results – sidebar"
        OFFERS_LIST_TOP = "offers_list_top", "Offers list – top"

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PENDING = "pending", "Pending review"
        ACTIVE = "active", "Active"
        PAUSED = "paused", "Paused"
        ENDED = "ended", "Ended"

    class Pricing(models.TextChoices):
        CPC = "cpc", "Cost per click"
        FLAT = "flat", "Flat fee per slot-week"

    offer = models.ForeignKey(Offer, on_delete=models.CASCADE, related_name="campaigns")
    name = models.CharField(max_length=200)
    placement = models.CharField(max_length=40, choices=Placement.choices)
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    pricing = models.CharField(max_length=10, choices=Pricing.choices)
    cpc_price = models.DecimalField("price per click (€)", max_digits=8, decimal_places=2, null=True, blank=True)
    budget = models.DecimalField("budget (€)", max_digits=10, decimal_places=2, null=True, blank=True)
    flat_fee_per_week = models.DecimalField("fee per week (€)", max_digits=10, decimal_places=2, null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = CampaignQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    def clean(self):
        errors = {}
        if self.start_date and self.end_date and self.end_date < self.start_date:
            errors["end_date"] = "End date must not be before the start date."
        if self.pricing == self.Pricing.CPC:
            if not self.cpc_price or self.cpc_price <= 0:
                errors["cpc_price"] = "CPC campaigns need a positive price per click."
            if not self.budget or self.budget <= 0:
                errors["budget"] = "CPC campaigns need a positive budget."
        elif self.pricing == self.Pricing.FLAT:
            if not self.flat_fee_per_week or self.flat_fee_per_week <= 0:
                errors["flat_fee_per_week"] = "Flat campaigns need a positive weekly fee."
        if errors:
            raise ValidationError(errors)

    @property
    def institution(self):
        return self.offer.institution

    # --- stats (use .with_stats() to avoid one query per campaign) ---
    def impression_count(self):
        if hasattr(self, "n_impressions"):
            return self.n_impressions
        return self.events.filter(type=AdEvent.Type.IMPRESSION).count()

    def click_count(self):
        if hasattr(self, "n_clicks"):
            return self.n_clicks
        return self.events.filter(type=AdEvent.Type.CLICK).count()

    def ctr(self):
        impressions = self.impression_count()
        return self.click_count() / impressions if impressions else 0.0

    # --- simulated billing: computed, never stored ---
    def weeks(self):
        return math.ceil(((self.end_date - self.start_date).days + 1) / 7)

    def spend(self):
        if self.pricing == self.Pricing.CPC:
            return min(self.click_count() * self.cpc_price, self.budget)
        # FLAT: fixed once approved, independent of traffic.
        return self.weeks() * self.flat_fee_per_week if self.approved_at else Decimal("0")

    def budget_exhausted(self):
        return self.pricing == self.Pricing.CPC and self.click_count() * self.cpc_price >= self.budget

    def is_servable(self, today=None):
        today = today or timezone.localdate()
        return (
            self.status == self.Status.ACTIVE
            and self.start_date <= today <= self.end_date
            and not self.budget_exhausted()
        )

    # --- status transitions ---
    def _transition(self, allowed_from, to, **extra):
        if self.status not in allowed_from:
            raise ValueError(f"Cannot change a {self.get_status_display().lower()} campaign to {to}.")
        self.status = to
        for field, value in extra.items():
            setattr(self, field, value)
        self.save(update_fields=["status", *extra])

    def submit(self):
        self._transition([self.Status.DRAFT], self.Status.PENDING)

    def approve(self):
        self._transition([self.Status.PENDING], self.Status.ACTIVE, approved_at=timezone.now())

    def reject(self):
        self._transition([self.Status.PENDING], self.Status.DRAFT)

    def pause(self):
        self._transition([self.Status.ACTIVE], self.Status.PAUSED)

    def resume(self):
        self._transition([self.Status.PAUSED], self.Status.ACTIVE)


class AdEvent(models.Model):
    """One impression or click. Deliberately no user reference (no profiling)."""

    class Type(models.TextChoices):
        IMPRESSION = "impression", "Impression"
        CLICK = "click", "Click"

    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name="events")
    type = models.CharField(max_length=20, choices=Type.choices)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    def __str__(self):
        return f"{self.type} – {self.campaign}"
