import math
from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from planner import engine, tax

MONEY = dict(max_digits=12, decimal_places=2)
MAX_GOAL = Decimal("1000000")
WARN_AFTER_YEARS = 10


class GoalBrief(models.Model):
    """Free-text (or dictated) description of the user's plans. One per user, editable."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="goal_brief")
    text = models.TextField(max_length=5000)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Goal(models.Model):
    class Liquidity(models.TextChoices):
        LIQUID = engine.LIQUID, "Liquid – I need access within a few days at any time"
        SEMI_LIQUID = engine.SEMI_LIQUID, "Semi-liquid – I might need it before the earliest date"
        LOCKED = engine.LOCKED, "Locked – I won't touch it before the earliest date"

    class Priority(models.IntegerChoices):
        ESSENTIAL = 1, "Essential"
        IMPORTANT = 2, "Important"
        NICE = 3, "Nice to have"

    class Source(models.TextChoices):
        MANUAL = "manual", "Manual"
        AI = "ai", "AI proposal"
        SUGGESTED = "suggested", "Suggested from bank export"

    class Status(models.TextChoices):
        PROPOSED = "proposed", "Proposed"
        ACTIVE = "active", "Active"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="goals")
    name = models.CharField(max_length=120)
    amount = models.DecimalField(
        "amount (€)", **MONEY, validators=[MinValueValidator(Decimal("0.01")), MaxValueValidator(MAX_GOAL)]
    )
    earliest_date = models.DateField(
        null=True, blank=True, help_text="Could you need the money earlier? Leave empty if not."
    )
    target_date = models.DateField(
        null=True, blank=True, help_text="When do you need it at the latest? Optional only for liquid goals."
    )
    liquidity = models.CharField(max_length=20, choices=Liquidity.choices, default=Liquidity.LOCKED)
    priority = models.PositiveSmallIntegerField(choices=Priority.choices, default=Priority.IMPORTANT)
    source = models.CharField(max_length=10, choices=Source.choices, default=Source.MANUAL)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)
    brief = models.ForeignKey(GoalBrief, null=True, blank=True, on_delete=models.SET_NULL, related_name="goals")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["priority", "earliest_date", "name"]

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        today = timezone.localdate()
        errors = {}
        if self.target_date is None:
            if self.liquidity != self.Liquidity.LIQUID:
                errors["target_date"] = "Only liquid goals (like an emergency buffer) can do without a date."
            self.earliest_date = None
        else:
            if self.earliest_date is None:
                self.earliest_date = self.target_date
            if self.target_date < today:
                errors["target_date"] = "The date must not be in the past."
            if self.earliest_date < today:
                errors["earliest_date"] = "The date must not be in the past."
            elif self.earliest_date > self.target_date:
                errors["earliest_date"] = "The earliest date must not be after the target date."
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        # Same defaults as clean(), also for goals created in code (seed, later AI proposals).
        if self.target_date is None:
            self.earliest_date = None
        elif self.earliest_date is None:
            self.earliest_date = self.target_date
        super().save(*args, **kwargs)

    @property
    def liquidity_label(self):
        return self.get_liquidity_display().split(" – ")[0]

    def warnings(self):
        if self.target_date and self.target_date > timezone.localdate() + timedelta(days=365 * WARN_AFTER_YEARS):
            return [f"“{self.name}” is more than {WARN_AFTER_YEARS} years away. Zinstreppe is built for 1–5 year goals."]
        return []

    def to_engine(self):
        return engine.Goal(
            name=self.name, amount=self.amount, earliest_date=self.earliest_date, target_date=self.target_date,
            liquidity=self.liquidity, priority=self.priority, id=self.pk,
        )


BUFFER_MONTHS = 2


def suggest_emergency_buffer(user, monthly_fixed_costs):
    """Propose a liquid, essential buffer of 2 months of fixed costs (rounded up to €50).

    Skipped if the user already has an undated liquid goal; an earlier open
    suggestion is updated instead of duplicated. Returns the proposal or None.
    """
    if monthly_fixed_costs <= 0 or user.goals.filter(
        status=Goal.Status.ACTIVE, liquidity=Goal.Liquidity.LIQUID, target_date__isnull=True
    ).exists():
        return None
    amount = math.ceil(monthly_fixed_costs * BUFFER_MONTHS / 50) * 50
    goal, _ = Goal.objects.update_or_create(
        user=user, status=Goal.Status.PROPOSED, source=Goal.Source.SUGGESTED,
        defaults={"name": "Emergency buffer", "amount": Decimal(amount), "liquidity": Goal.Liquidity.LIQUID,
                  "priority": Goal.Priority.ESSENTIAL, "target_date": None, "earliest_date": None},
    )
    return goal


class Budget(models.Model):
    class Method(models.TextChoices):
        MANUAL = "manual", "Entered manually"
        ESTIMATED = "estimated", "Estimated from bank export"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="budget")
    monthly_savings = models.DecimalField(
        "monthly savings (€)", **MONEY, validators=[MinValueValidator(Decimal("0"))],
        help_text="How much you can put aside each month.",
    )
    starting_capital = models.DecimalField(
        "starting capital (€)", **MONEY, default=0, validators=[MinValueValidator(Decimal("0"))],
        help_text="Savings you already have and want to use for your goals.",
    )
    method = models.CharField(max_length=10, choices=Method.choices, default=Method.MANUAL)
    estimated_fcf = models.DecimalField(**MONEY, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def to_engine(self):
        return engine.Budget(monthly_savings=self.monthly_savings, starting_capital=self.starting_capital)


class PlannedCashflow(models.Model):
    class Direction(models.TextChoices):
        INFLOW = "in", "Money in (e.g. bonus, tax refund)"
        OUTFLOW = "out", "Money out (e.g. holiday, deposit)"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="planned_cashflows")
    date = models.DateField()
    direction = models.CharField(max_length=3, choices=Direction.choices)
    amount = models.DecimalField("amount (€)", **MONEY, validators=[MinValueValidator(Decimal("0.01"))])
    label = models.CharField(max_length=120)
    certain = models.BooleanField(
        "certain", default=True,
        help_text="Untick if this might not happen (e.g. a bonus that isn't promised). Essential goals and planned "
                  "payments never rely on uncertain income.",
    )

    class Meta:
        ordering = ["date"]

    def clean(self):
        super().clean()
        if self.date and self.date < timezone.localdate():
            raise ValidationError({"date": "Planned payments lie in the future."})

    @property
    def signed_amount(self):
        return self.amount if self.direction == self.Direction.INFLOW else -self.amount

    def to_engine(self):
        return engine.Cashflow(date=self.date, amount=self.signed_amount, label=self.label, certain=self.certain)


class ImportSession(models.Model):
    """Temporary: exists only while a bank export is reviewed. Deleted on "Use estimate",
    "Delete my bank data", or after 24 hours (see purge_bank_data)."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="import_sessions")
    created_at = models.DateTimeField(auto_now_add=True)
    file_count = models.PositiveSmallIntegerField(default=0)
    # Only set while the user maps the columns of an unknown format; cleared right after.
    pending_table = models.JSONField(null=True, blank=True)
    savings_continue = models.BooleanField(default=False)

    RETENTION = timedelta(hours=24)

    @classmethod
    def purge_stale(cls):
        return cls.objects.filter(created_at__lt=timezone.now() - cls.RETENTION).delete()[0]


class Transaction(models.Model):
    """One masked bank transaction. No counterparty column is ever stored."""

    session = models.ForeignKey(ImportSession, on_delete=models.CASCADE, related_name="transactions")
    date = models.DateField()
    amount = models.DecimalField(**MONEY)
    description = models.CharField(max_length=140)
    category = models.CharField(max_length=20)
    one_off = models.BooleanField(default=False)
    file_index = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["date", "pk"]


class StatementSummary(models.Model):
    """What we keep long-term from a bank export: monthly aggregates only."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="statement_summary")
    months = models.JSONField(help_text="[{month, income, fixed, variable, savings, fcf, by_category}]")
    median = models.DecimalField(**MONEY)
    low = models.DecimalField(**MONEY)
    high = models.DecimalField(**MONEY)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def month_count(self):
        return len(self.months)


RATING_CHOICES = [(r, r) for r in ("AAA", "AA+", "AA", "AA-", "A+", "A", "A-")]


class LadderSettings(models.Model):
    """The user's optimizer settings (plan §3). Defaults as decided with the user."""

    class ShareClass(models.TextChoices):
        ANY = "any", "No preference (cheapest wins)"
        ACC = "acc", "Accumulating"
        DIST = "dist", "Distributing"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ladder_settings")
    min_rating = models.CharField(
        "minimum country rating", max_length=4, choices=RATING_CHOICES, default="A-",
        help_text="Deposits only in countries rated at least this (S&P). ETFs: average rating.",
    )
    min_rung = models.DecimalField(
        "minimum rung (€)", **MONEY, default=Decimal("250"),
        validators=[MinValueValidator(Decimal("0")), MaxValueValidator(Decimal("100000"))],
        help_text="Smaller amounts stay in call money.",
    )
    max_accounts = models.PositiveSmallIntegerField(
        "maximum number of accounts", null=True, blank=True, validators=[MinValueValidator(1)],
        help_text="Your existing brokers plus new accounts the plan opens. Empty = no limit.",
    )
    new_account_hurdle = models.DecimalField(
        "new-account hurdle (€)", **MONEY, default=Decimal("25"), validators=[MinValueValidator(Decimal("0"))],
        help_text="Propose a new account only if it earns at least this much more over the rung's life.",
    )
    share_class = models.CharField("ETF share class", max_length=4, choices=ShareClass.choices, default=ShareClass.ANY)


class TaxProfile(models.Model):
    """German capital-income tax inputs (plan §3b). Used for calculations only, not tax advice."""

    class Mode(models.TextChoices):
        STANDARD = tax.STANDARD, "Flat tax (Abgeltungsteuer)"
        NV = tax.NV_CERTIFICATE, "Income below the basic allowance (NV certificate): no tax"
        PERSONAL = tax.PERSONAL_RATE, "Lower personal rate (Günstigerprüfung in the tax return)"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tax_profile")
    allowance = models.DecimalField(
        "saver's allowance (€ per year)", **MONEY, default=Decimal("1000"),
        choices=[(Decimal("1000.00"), "€1,000 – single"), (Decimal("2000.00"), "€2,000 – married, joint assessment")],
    )
    used_elsewhere = models.DecimalField(
        "allowance already used elsewhere (€ per year)", **MONEY, default=Decimal("0"),
        validators=[MinValueValidator(Decimal("0"))],
        help_text="e.g. interest or dividends from accounts outside this plan.",
    )
    church_tax = models.PositiveSmallIntegerField(
        "church tax", default=0, choices=[(0, "None"), (8, "8 % (Bavaria, Baden-Württemberg)"), (9, "9 % (other states)")],
    )
    mode = models.CharField("how your capital income is taxed", max_length=14, choices=Mode.choices, default=Mode.STANDARD)
    personal_rate = models.DecimalField(
        "estimated personal tax rate (%)", max_digits=5, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(Decimal("0")), MaxValueValidator(Decimal("26.375"))],
    )
    files_tax_return = models.BooleanField("I file a tax return", default=False)

    def clean(self):
        super().clean()
        errors = {}
        if self.mode == self.Mode.PERSONAL and self.personal_rate is None:
            errors["personal_rate"] = "Enter your estimated personal rate for this option."
        if self.used_elsewhere is not None and self.allowance is not None and self.used_elsewhere > self.allowance:
            errors["used_elsewhere"] = "This can't be more than your allowance."
        if errors:
            raise ValidationError(errors)

    def to_engine(self):
        return tax.TaxProfile(
            allowance=float(self.allowance), used_elsewhere=float(self.used_elsewhere), church_pct=self.church_tax,
            mode=self.mode, personal_rate=float(self.personal_rate) if self.personal_rate is not None else None,
            files_return=self.files_tax_return,
        )
