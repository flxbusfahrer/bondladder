import math
from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import NON_FIELD_ERRORS, ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from core.texts import T
from planner import engine, tax
from planner import clock

MONEY = dict(max_digits=12, decimal_places=2)
MAX_GOAL = Decimal("1000000")
WARN_AFTER_YEARS = 10

# Limits that keep one plan's computation small (the optimizer's work grows with the horizon and the number of
# goals, payments and investments). They matter most when the app is hosted, but apply everywhere.
MAX_YEARS_AHEAD = 40
MAX_YEARS_BACK = 10  # purchase dates of investments
MAX_GOALS = 20
MAX_CASHFLOWS = 50
MAX_HOLDINGS = 50


def years_from(day, years):
    """The same calendar day `years` later (or earlier); 29 Feb becomes 28 Feb."""
    try:
        return day.replace(year=day.year + years)
    except ValueError:
        return day.replace(year=day.year + years, day=28)


def latest_date():
    return years_from(clock.today(), MAX_YEARS_AHEAD)


def too_far_error():
    return _("At most %(years)s years ahead.") % {"years": MAX_YEARS_AHEAD}


def count_error(limit):
    return _("You can have at most %(n)s of these. Delete one first.") % {"n": limit}


class GoalBrief(models.Model):
    """Free-text (or dictated) description of the user's plans. One per user, editable."""

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="goal_brief")
    text = models.TextField(max_length=5000)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Goal(models.Model):
    class Liquidity(models.TextChoices):
        LIQUID = engine.LIQUID, _("Liquid – I need access within a few days at any time")
        SEMI_LIQUID = engine.SEMI_LIQUID, _("Semi-liquid – I might need it before the earliest date")
        LOCKED = engine.LOCKED, _("Locked – I won't touch it before the earliest date")

    class Priority(models.IntegerChoices):
        ESSENTIAL = 1, _("Essential")
        IMPORTANT = 2, _("Important")
        NICE = 3, _("Nice to have")

    class Source(models.TextChoices):
        MANUAL = "manual", _("Manual")
        AI = "ai", _("AI proposal")
        SUGGESTED = "suggested", _("Suggested from bank export")

    class Status(models.TextChoices):
        PROPOSED = "proposed", _("Proposed")
        ACTIVE = "active", _("Active")
        DONE = "done", _("Achieved")  # the money was used (confirmed on "Track goals")

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="goals")
    name = models.CharField(max_length=120)
    amount = models.DecimalField(
        _("amount (€)"), **MONEY, validators=[MinValueValidator(Decimal("0.01")), MaxValueValidator(MAX_GOAL)]
    )
    earliest_date = models.DateField(
        null=True, blank=True, help_text=_("Could you need the money earlier? Leave empty if not.")
    )
    target_date = models.DateField(
        null=True, blank=True, help_text=_("When do you need it at the latest? Optional only for liquid goals.")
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
        today = clock.today()
        errors = {}
        if self.target_date is None:
            if self.liquidity != self.Liquidity.LIQUID:
                errors["target_date"] = _("Only liquid goals (like an emergency buffer) can do without a date.")
            self.earliest_date = None
        else:
            if self.earliest_date is None:
                self.earliest_date = self.target_date
            if self.target_date < today:
                errors["target_date"] = _("The date must not be in the past.")
            if self.earliest_date < today:
                errors["earliest_date"] = _("The date must not be in the past.")
            elif self.earliest_date > self.target_date:
                errors["earliest_date"] = _("The earliest date must not be after the target date.")
            if self.target_date > latest_date():
                errors["target_date"] = too_far_error()
        if self.pk is None and self.user_id and \
                Goal.objects.filter(user_id=self.user_id).exclude(status=self.Status.DONE).count() >= MAX_GOALS:
            errors[NON_FIELD_ERRORS] = count_error(MAX_GOALS)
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
        if self.target_date and self.target_date > clock.today() + timedelta(days=365 * WARN_AFTER_YEARS):
            return [_("“%(name)s” is more than %(years)s years away. Zinstreppe is built for 1–5 year goals.")
                    % {"name": self.name, "years": WARN_AFTER_YEARS}]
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
    goal, _created = Goal.objects.update_or_create(
        user=user, status=Goal.Status.PROPOSED, source=Goal.Source.SUGGESTED,
        defaults={"name": "Emergency buffer", "amount": Decimal(amount), "liquidity": Goal.Liquidity.LIQUID,
                  "priority": Goal.Priority.ESSENTIAL, "target_date": None, "earliest_date": None},
    )
    return goal


class Budget(models.Model):
    class Method(models.TextChoices):
        MANUAL = "manual", _("Entered manually")
        ESTIMATED = "estimated", _("Estimated from bank export")

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="budget")
    monthly_savings = models.DecimalField(
        _("monthly savings (€)"), **MONEY, validators=[MinValueValidator(Decimal("0"))],
        help_text=_("How much you can put aside each month."),
    )
    starting_capital = models.DecimalField(
        _("money available now (€)"), **MONEY, default=0, validators=[MinValueValidator(Decimal("0"))],
        help_text=_("Savings in your current account or call money that you want to use for your goals (not money "
                    "already in fixed deposits, Bunds or ETFs)."),
    )
    # When starting_capital was last entered. The cash balance is starting_capital plus every confirmed cash event
    # since then (planner.tracking); monthly check-ins count from this date.
    cash_set_at = models.DateTimeField(default=clock.now)
    method = models.CharField(max_length=10, choices=Method.choices, default=Method.MANUAL)
    estimated_fcf = models.DecimalField(**MONEY, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def to_engine(self, cash=None, today=None):
        """`cash`: the tracked balance (planner.tracking.cash_available); defaults to the entered amount."""
        return engine.Budget(monthly_savings=self.monthly_savings,
                             starting_capital=self.starting_capital if cash is None else cash,
                             savings_anchor=self.cash_set_at.date() if today is not None else None)


class PlannedCashflow(models.Model):
    class Direction(models.TextChoices):
        INFLOW = "in", _("Money in (e.g. bonus, tax refund)")
        OUTFLOW = "out", _("Money out (e.g. holiday, deposit)")

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="planned_cashflows")
    date = models.DateField()
    direction = models.CharField(max_length=3, choices=Direction.choices)
    amount = models.DecimalField(_("amount (€)"), **MONEY, validators=[MinValueValidator(Decimal("0.01"))])
    label = models.CharField(max_length=120)
    class Status(models.TextChoices):
        PLANNED = "planned", _("Planned")
        DONE = "done", _("Happened")
        SKIPPED = "skipped", _("Didn't happen")

    status = models.CharField(max_length=8, choices=Status.choices, default=Status.PLANNED)
    certain = models.BooleanField(
        _("certain"), default=True,
        help_text=_("Untick if this might not happen (e.g. a bonus that isn't promised). Essential goals and planned "
                    "payments never rely on uncertain income."),
    )

    class Meta:
        ordering = ["date"]

    def clean(self):
        super().clean()
        if self.date and self.date < clock.today():
            raise ValidationError({"date": _("Planned payments lie in the future.")})
        if self.date and self.date > latest_date():
            raise ValidationError({"date": too_far_error()})
        if self.pk is None and self.user_id and \
                PlannedCashflow.objects.filter(user_id=self.user_id, status=self.Status.PLANNED).count() >= MAX_CASHFLOWS:
            raise ValidationError(count_error(MAX_CASHFLOWS))

    @property
    def signed_amount(self):
        return self.amount if self.direction == self.Direction.INFLOW else -self.amount

    def to_engine(self):
        return engine.Cashflow(date=self.date, amount=self.signed_amount, label=self.label, certain=self.certain,
                               id=self.pk)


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
    months = models.JSONField(help_text=_("[{month, income, fixed, variable, savings, fcf, by_category}]"))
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
        ANY = "any", _("No preference (cheapest wins)")
        ACC = "acc", _("Accumulating")
        DIST = "dist", _("Distributing")

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ladder_settings")
    min_rating = models.CharField(
        _("minimum country rating"), max_length=4, choices=RATING_CHOICES, default="A-",
        help_text=_("Deposits only in countries rated at least this (S&P). ETFs: average rating."),
    )
    min_rung = models.DecimalField(
        _("minimum rung (€)"), **MONEY, default=Decimal("250"),
        validators=[MinValueValidator(Decimal("0")), MaxValueValidator(Decimal("100000"))],
        help_text=_("Smaller amounts stay in call money."),
    )
    max_accounts = models.PositiveSmallIntegerField(
        _("maximum number of accounts"), null=True, blank=True, validators=[MinValueValidator(1)],
        help_text=_("Your existing brokers plus new accounts the plan opens. Empty = no limit."),
    )
    new_account_hurdle = models.DecimalField(
        _("new-account hurdle (€)"), **MONEY, default=Decimal("25"), validators=[MinValueValidator(Decimal("0"))],
        help_text=_("Propose a new account only if it earns at least this much more over the rung's life."),
    )
    share_class = models.CharField(_("ETF share class"), max_length=4, choices=ShareClass.choices, default=ShareClass.ANY)
    # Investment universe (plan §4): stored as exclusions, so new asset types or countries are included.
    excluded_asset_types = models.JSONField(default=list, blank=True)
    excluded_countries = models.JSONField(default=list, blank=True)
    tax_auto_only = models.BooleanField(
        _("only products where the tax is deducted automatically"), default=False,
        help_text=_("Leaves out deposits at banks that don't withhold German tax. You'd otherwise declare that interest "
                    "in your tax return (Anlage KAP)."),
    )
    universe_saved_at = models.DateTimeField(null=True, blank=True)

    class RateAssumption(models.TextChoices):
        CONSTANT = "constant", _("Rates stay as today")
        FORWARD = "forward", _("Rates implied by today's market")

    # Rates for future investments (plan §5).
    rate_assumption = models.CharField(
        _("rates for future investments"), max_length=8, choices=RateAssumption.choices, default=RateAssumption.CONSTANT,
    )
    curve_code = models.CharField(_("yield curve"), max_length=20, default="DE-GOV")
    custom_curve = models.JSONField(
        null=True, blank=True, help_text='The user\'s edited curve: {"short_rate": %, "points": [[years, %], ...], '
                                         '"base": {...official curve it was edited from}}. Empty = official data.',
    )
    custom_curve_base_as_of = models.DateField(null=True, blank=True)
    # Rate scenario ("Interest rate risk", planner.rate_risk): {"events": [{"date", "shape", "bp" | "deltas"}],
    # "beta_term", "beta_call", "applied"}. Applied = the plan follows it on top of the rate assumption.
    rate_scenario = models.JSONField(null=True, blank=True)

    @property
    def scenario_applied(self):
        return bool((self.rate_scenario or {}).get("applied") and (self.rate_scenario or {}).get("events"))


class TaxProfile(models.Model):
    """German capital-income tax inputs (plan §3b). Used for calculations only, not tax advice."""

    class Mode(models.TextChoices):
        STANDARD = tax.STANDARD, _("Flat tax (Abgeltungsteuer)")
        NV = tax.NV_CERTIFICATE, _("Income below the basic allowance (NV certificate): no tax")
        PERSONAL = tax.PERSONAL_RATE, _("Lower personal rate (Günstigerprüfung in the tax return)")

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tax_profile")
    allowance = models.DecimalField(
        _("saver's allowance (€ per year)"), **MONEY, default=Decimal("1000"),
        choices=[(Decimal("1000.00"), _("€1,000 – single")), (Decimal("2000.00"), _("€2,000 – married, joint assessment"))],
    )
    used_elsewhere = models.DecimalField(
        _("allowance already used elsewhere (€ per year)"), **MONEY, default=Decimal("0"),
        validators=[MinValueValidator(Decimal("0"))],
        help_text=_("e.g. interest or dividends from accounts outside this plan."),
    )
    church_tax = models.PositiveSmallIntegerField(
        _("church tax"), default=0, choices=[(0, _("None")), (8, _("8 % (Bavaria, Baden-Württemberg)")), (9, _("9 % (other states)"))],
    )
    mode = models.CharField(_("how your capital income is taxed"), max_length=14, choices=Mode.choices, default=Mode.STANDARD)
    personal_rate = models.DecimalField(
        _("estimated personal tax rate (%)"), max_digits=5, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(Decimal("0")), MaxValueValidator(Decimal("26.375"))],
    )
    files_tax_return = models.BooleanField(_("I file a tax return"), default=False)

    def clean(self):
        super().clean()
        errors = {}
        if self.mode == self.Mode.PERSONAL and self.personal_rate is None:
            errors["personal_rate"] = _("Enter your estimated personal rate for this option.")
        if self.used_elsewhere is not None and self.allowance is not None and self.used_elsewhere > self.allowance:
            errors["used_elsewhere"] = _("This can't be more than your allowance.")
        if errors:
            raise ValidationError(errors)

    def to_engine(self):
        return tax.TaxProfile(
            allowance=float(self.allowance), used_elsewhere=float(self.used_elsewhere), church_pct=self.church_tax,
            mode=self.mode, personal_rate=float(self.personal_rate) if self.personal_rate is not None else None,
            files_return=self.files_tax_return,
        )


# --- tracking: what actually happened (plan → do → track) --------------------------------------------

class Holding(models.Model):
    """A fixed-term investment the user actually made (fixed deposit, Bund, target-maturity ETF). The optimizer
    treats it as fixed: its payout at maturity flows back into the plan. Call money counts as cash, not here."""

    class Status(models.TextChoices):
        OPEN = "open", _("Open")
        CLOSED = "closed", _("Paid out")

    TYPES = [("fixed_deposit", _("Fixed deposit")), ("bund", _("Bund")), ("tm_etf", _("Target-maturity ETF"))]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="holdings")
    goal = models.ForeignKey(Goal, null=True, blank=True, on_delete=models.SET_NULL, related_name="holdings")
    cashflow = models.ForeignKey(PlannedCashflow, null=True, blank=True, on_delete=models.SET_NULL,
                                 related_name="holdings", help_text=_("A planned payment this money is set aside for"))
    type = models.CharField(max_length=20, choices=TYPES)
    product_id = models.CharField(max_length=60, blank=True)
    name = models.CharField(_("product"), max_length=250)
    issuer = models.CharField(max_length=200)
    account = models.CharField(_("bought via"), max_length=200, help_text=_("Bank, platform (e.g. Raisin) or broker"))
    amount = models.DecimalField(_("amount invested (€)"), **MONEY, validators=[MinValueValidator(Decimal("0.01"))])
    rate_pa = models.DecimalField(_("rate / yield (% p.a.)"), max_digits=6, decimal_places=3)
    start = models.DateField(_("bought on"))
    maturity = models.DateField(_("matures on"))
    payout = models.DecimalField(_("expected payout at maturity (€)"), **MONEY,
                                 help_text=_("Principal plus interest you get back at maturity, before tax."))
    tax_auto = models.BooleanField(_("tax deducted automatically"), default=True)
    status = models.CharField(max_length=6, choices=Status.choices, default=Status.OPEN)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["maturity", "pk"]

    def __str__(self):
        return f"{self.name} ({self.issuer})"

    def clean(self):
        super().clean()
        if self.start and self.maturity and self.maturity <= self.start:
            raise ValidationError({"maturity": _("The maturity must be after the purchase date.")})
        if self.maturity and self.maturity > latest_date():
            raise ValidationError({"maturity": too_far_error()})
        if self.start and self.start < years_from(clock.today(), -MAX_YEARS_BACK):
            raise ValidationError({"start": _("At most %(years)s years back.") % {"years": MAX_YEARS_BACK}})
        if self.pk is None and self.user_id and \
                Holding.objects.filter(user_id=self.user_id, status=self.Status.OPEN).count() >= MAX_HOLDINGS:
            raise ValidationError(count_error(MAX_HOLDINGS))
        if self.payout is not None and self.amount is not None and self.payout < self.amount * Decimal("0.5"):
            raise ValidationError({"payout": _("That's less than half the amount invested: please check.")})


class CashEvent(models.Model):
    """A confirmed change of the user's cash (current account + call money). The balance is
    Budget.starting_capital plus every event created after Budget.cash_set_at."""

    class Kind(models.TextChoices):
        CHECKIN = "checkin", _("Monthly saving")
        INCOME = "income", _("Money in")
        PAYMENT = "payment", _("Payment")
        PURCHASE = "purchase", _("Investment bought")
        MATURITY = "maturity", _("Investment paid out")
        GOAL = "goal", _("Goal: money used")

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="cash_events")
    kind = models.CharField(max_length=10, choices=Kind.choices)
    date = models.DateField(help_text=_("When it happened"))
    amount = models.DecimalField(**MONEY, help_text=_("Signed: money in > 0, money out < 0"))
    label = models.CharField(max_length=200)
    period = models.DateField(null=True, blank=True, help_text=_("Check-ins: the saving date this confirms"))
    cashflow = models.ForeignKey(PlannedCashflow, null=True, blank=True, on_delete=models.SET_NULL)
    holding = models.ForeignKey(Holding, null=True, blank=True, on_delete=models.SET_NULL)
    goal = models.ForeignKey(Goal, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(default=clock.now)

    class Meta:
        ordering = ["-created_at", "-pk"]

    @property
    def display_label(self):
        """The label in the reader's language, rebuilt from the event's data. `label` keeps the English text it
        was created with (shown if the linked holding or goal is gone, and for incomes/payments the user's own)."""
        if self.kind == self.Kind.CHECKIN and self.period:
            return T("Monthly saving %(month)s", month=f"{self.period:%b %Y}")
        if self.kind == self.Kind.PURCHASE and self.holding_id and self.holding:
            return T("Bought: %(name)s (%(issuer)s)", name=self.holding.name, issuer=self.holding.issuer)
        if self.kind == self.Kind.MATURITY and self.holding_id and self.holding:
            return T("Paid out: %(name)s (%(issuer)s)", name=self.holding.name, issuer=self.holding.issuer)
        if self.kind == self.Kind.GOAL and self.goal_id and self.goal:
            return T("Goal: %(goal)s", goal=self.goal.name)
        return self.label
