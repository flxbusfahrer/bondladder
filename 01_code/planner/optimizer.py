"""Ladder optimizer v2 (plan "Ladder v2", reviewed with Marius). Pure Python, deterministic, ad-blind.

Base case: "if today's rates stay unchanged – not a forecast" (static curve, see valuation.py).

Money arrives in tranches: starting capital today, monthly savings collected and invested quarterly
(plus before each goal date), every planned income on its exact date, and maturities that come back
before a goal date: re-invested if more than 90 days are left, otherwise parked in a visible call-money
rung (at the parking account, see _Planner.update_parking) if at least 30 days are left. Tranches are processed in date order:
1. Allocation (plan §1.4): each tranche goes to the goal with the earliest deadline first (EDF), but a
   lower-priority goal only gets what higher-priority goals can spare: their remaining need must stay
   covered by certain future tranches ("room" logic of engine.check_feasibility). Planned payments
   are priority 0. Uncertain income never funds essential goals or planned payments.
2. Product choice (plan §1.5): every eligible product is valued at the goal's earliest date after fees
   and after the extra tax it causes; a new account only if it beats existing accounts by the hurdle.
   Tranches below the minimum rung or within 90 days of the goal date go to call money. Payouts that come
   back shortly before the goal date (under 30 days) wait in call money implicitly (dashed in the chart).
3. Sizing: a rung gets just enough money to reach the goal; goals are sized after tax (iterated).
Planned payments are funded on a guarantee basis: floating interest at 0 %, no ETFs, money back at
least 7 days before the payment. The method is greedy and makes no optimality claim; the order of
goals can matter.
"""
import heapq
import math
from collections import defaultdict
from dataclasses import dataclass, field, replace
from datetime import date, timedelta

from core.texts import T, code_of, english, join_lazy
from planner import curves, tax, valuation as val
from planner.engine import (
    ALLOWED_INSTRUMENTS, BUND, CALL_MONEY, FIXED_DEPOSIT, LIQUID, LOCKED, MM_ETF, TM_ETF, Goal, months_of_saving,
)

UNDATED_HORIZON_DAYS = 365  # valuation window for goals without a date (e.g. the emergency buffer)
PARK_DAYS = 90  # tranches closer than this to the goal date stay in call money
REINVEST_GAP_DAYS = 90  # maturities earlier than this before the goal date are re-invested
VISIBLE_PARKING_MIN_DAYS = 30  # payouts released at least this long before the goal get their own call-money rung
RESERVE_LEAD_DAYS = 7  # money for a planned payment is back ≥ 5 business days before it
PRACTICALLY_EQUAL_PP = 0.05
SWEEP_MONTHS = 3
TAX_ITERATIONS = 3
EXACT_CANDIDATES = 12  # options valued exactly after the fast pre-screen
MAX_ALTERNATIVES = 5
MIN_TERM_DAYS = 30
MIN_ALLOCATION = 1.0  # don't create rungs for rounding remainders
CURRENT_ACCOUNT = "Current account"  # account identifier (sets, stored holdings); shown as CURRENT_ACCOUNT_LABEL
CURRENT_ACCOUNT_LABEL = T("Current account")
CASH_NAME = "Interest on cash"  # Quote.name of a broker's cash account (identifier); shown via quote_name()
HELD_INSURANCE_NOTE = "Deposit insurance as when you bought it"
RESERVE_TYPES = frozenset({CALL_MONEY, FIXED_DEPOSIT, BUND})
RATING_NOTCHES = ["AAA", "AA+", "AA", "AA-", "A+", "A", "A-", "BBB+", "BBB", "BBB-", "BB+", "BB", "BB-"]
# Texts are lazy (core.texts.T): the result is cached for every language and translated when a page shows it.
TYPE_LABELS = {CALL_MONEY: T("Call money"), FIXED_DEPOSIT: T("Fixed deposit"), BUND: T("Bund"),
               TM_ETF: T("Target-maturity ETF"), MM_ETF: T("Money-market ETF"), None: CURRENT_ACCOUNT_LABEL}
KNOWN_NOTES = {
    CASH_NAME: T("Interest on cash"), HELD_INSURANCE_NOTE: T("Deposit insurance as when you bought it"),
    # Deposit insurance of broker cash as written in brokers.csv (shown in the reader's language).
    "statutory DE via partner banks": T("Statutory deposit insurance (Germany) via partner banks"),
    "statutory DE via the partner bank": T("Statutory deposit insurance (Germany) via the partner bank"),
    "statutory DE (ING-DiBa)": T("Statutory deposit insurance (Germany, ING-DiBa)"),
    "statutory DE (Commerzbank)": T("Statutory deposit insurance (Germany, Commerzbank)"),
}


def quote_name(q):
    """A product's name for display (our own generic names translated, product names as they are)."""
    return KNOWN_NOTES.get(q.name, q.name)


def insurance_text(q):
    """The product's deposit-insurance note for display ('' if none)."""
    return KNOWN_NOTES.get(q.insurance_note, q.insurance_note)


def notch(rating):
    return RATING_NOTCHES.index(rating) + 1 if rating in RATING_NOTCHES else 99


# --- inputs ------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Quote:
    id: str
    type: str
    name: str
    issuer: str
    isin: str = ""
    platform: str = "Bank"
    country: str = ""
    rating: str = ""
    insured: bool = False
    insurance_limit: float | None = None
    yield_pa: float = 0.0
    yield_as_of: date | None = None
    term_months: int | None = None
    maturity: date | None = None
    payouts_per_year: int = 1
    accumulating: bool = False
    rate_basis: str = "nominal"
    day_count: str = "ACT/365"
    min_amount: float = 0.0
    max_amount: float | None = None
    tax_auto: str = "unknown"  # yes, no, unknown (unknown counts as no)
    ter_pa: float = 0.0
    coupon_pa: float = 0.0
    price: float | None = None
    promo_yield_pa: float | None = None
    promo_months: int | None = None  # bonus period counted from the planning date (account opened now)
    promo_until: date | None = None  # bonus ends on this date (wins over promo_months)
    target_customer: str = "all"  # all, new, new_money
    eligible: bool = True
    fund_id: str = ""
    replication: str = ""
    avg_rating: str = ""
    duration: float | None = None
    wam: float | None = None
    sample: bool = False  # conditions are sample values (broker cash)
    insurance_note: str = ""

    @property
    def display_name(self):
        """The name for display (translated if it is one of our generic names, e.g. a broker's cash account)."""
        return quote_name(self)

    @property
    def is_security(self):
        return self.type in (BUND, TM_ETF, MM_ETF)

    @property
    def account(self):
        """The account the user needs: a platform (Raisin counts once) or the bank/broker itself."""
        return self.platform if self.platform in ("Raisin", "Check24") else self.issuer

    @property
    def tax_institution(self):
        """Who withholds the tax (exemption order there), or which bank goes into the tax return."""
        if self.tax_auto == "yes":
            return self.account
        return self.issuer if self.account == self.issuer else f"{self.issuer} (via {self.account})"


@dataclass(frozen=True)
class BrokerQuote:
    name: str
    fee_fixed: float = 0.0
    fee_pct: float = 0.0
    fee_min: float | None = None
    fee_max: float | None = None
    free_from: float | None = None
    custody_month: float = 0.0
    min_bond_order: float = 0.0
    cash_rate: float = 0.0
    cash_cap: float | None = None
    cash_payouts: int = 12
    cash_tax_auto: bool = True
    cash_insurance: str = ""
    verified: bool = False
    sample_fields: tuple = ()

    def cash_quote(self):
        """Every broker pays interest on cash: offered as call money (plan v2 Phase 0)."""
        return Quote(
            id=f"cash-{self.name}", type=CALL_MONEY, name=CASH_NAME, issuer=self.name, platform="Broker",
            country="DE", rating="AAA", insured=True, insurance_limit=100000.0, yield_pa=self.cash_rate,
            payouts_per_year=self.cash_payouts, accumulating=True, max_amount=self.cash_cap,
            # A verified broker wins over leftover sample flags (ticking "verified" in the panel must clear the badge).
            tax_auto="yes" if self.cash_tax_auto else "no",
            sample=not self.verified and "cash_rate_pct" in self.sample_fields,
            insurance_note=self.cash_insurance,
        )


@dataclass(frozen=True)
class Market:
    quotes: tuple
    brokers: tuple
    as_of: date
    estr: float = 0.0
    kind: str = "demo"
    curve: tuple = ()  # official curve: ((years, yield %), ...)
    curve_type: str = "par"  # par (Bundesbank Federal securities) or zero
    curve_freq: int = 1  # coupon frequency of par yields (US Treasuries would be 2)
    float_curve: tuple = ()  # €STR swap (OIS) curve for floating rates: ((years, rate %), ...); () = none


@dataclass(frozen=True)
class Holding:
    """A fixed-term investment the user already made (planner.models.Holding). Treated as fixed: it pays
    `payout` on `maturity` (expected at purchase, before tax) for its goal or planned payment."""
    id: int
    type: str
    name: str
    issuer: str
    account: str
    amount: float
    rate: float
    start: date
    maturity: date
    payout: float
    tax_auto: bool = True
    goal_id: int | None = None
    cashflow_id: int | None = None
    product_id: str = ""


def saving_dates(today, until, anchor=None):
    """Dates of the future monthly savings up to the month of `until`: one month apart from `anchor` (the day the
    user last entered their cash; check-ins confirm the past ones) or, without an anchor, from today."""
    limit = val.add_months(today, months_of_saving(today, until))
    if anchor is None:
        return val.month_dates(today, months_of_saving(today, until))
    out, k = [], 1
    while True:
        d = val.add_months(anchor, k)
        if d > limit:
            return out
        if d > today:
            out.append(d)
        k += 1


@dataclass(frozen=True)
class Preferences:
    # Sorted tuples (not sets): str(prefs) is part of the ladder cache key and must not depend on hash order.
    min_rating: str = "A-"
    min_rung: float = 250.0
    my_brokers: tuple = ()
    max_accounts: int | None = None
    hurdle: float = 25.0
    share_class: str = "any"  # any, acc, dist
    # Investment universe (plan §4). Exclusions, so new types/countries in later data are included.
    excluded_asset_types: tuple = ()  # call money can't be excluded (parking, short periods, small amounts)
    excluded_countries: tuple = ()  # bank deposits only (ISO codes)
    tax_auto_only: bool = False  # only deposits/cash where the tax is deducted automatically
    # Rates for future investments (plan §5): "constant" (today's curve stays) or "forward" (implied forwards).
    rate_assumption: str = "constant"
    custom_curve: tuple = ()  # the user's edited curve (same convention as Market.curve); () = official
    custom_short_rate: float | None = None  # the user's overnight rate (%), None = official
    # A rate scenario on top of the assumption (planner.curves.Overlay, "Interest rate risk"); None = none.
    scenario: curves.Overlay | None = None


def rate_model(market, prefs, today):
    """The rate assumption for one optimizer run: official curve Z (+ the user's curve Ẑ), mode, today."""
    official = curves.fit_curve(market.curve, market.curve_type, market.curve_freq, market.estr if market.curve else None)
    user = None
    if prefs.custom_curve:
        short = prefs.custom_short_rate if prefs.custom_short_rate is not None else market.estr
        user = curves.fit_curve(prefs.custom_curve, market.curve_type, market.curve_freq, short)
    floating = curves.fit_curve(market.float_curve, "ois", 1, market.estr) if market.float_curve else None
    overlay = prefs.scenario.after(today) if prefs.scenario is not None else curves.NO_OVERLAY
    return curves.RateModel(official, user, prefs.rate_assumption, today, floating=floating, overlay=overlay)


def is_broker_cash(q):
    return q.type == CALL_MONEY and q.platform == "Broker"


def universe_allows(q, prefs):
    """The investment universe filter, shared by the optimizer and the universe page's counts.

    - asset types: any except call money can be excluded;
    - deposits (fixed deposits, call money at banks): deposit-insured, country rating at least the minimum,
      country not excluded, and (optionally) tax deducted automatically;
    - interest on broker cash: only the tax filter (its country is the broker's, always DE in our data);
    - target-maturity ETFs: average rating at least the minimum. Bunds are DE/AAA and taxed by the broker.
    """
    if not q.eligible:
        return False
    if q.type != CALL_MONEY and q.type in prefs.excluded_asset_types:
        return False
    if is_broker_cash(q):
        return not prefs.tax_auto_only or q.tax_auto == "yes"
    if q.type in (FIXED_DEPOSIT, CALL_MONEY):
        return (q.insured and notch(q.rating) <= notch(prefs.min_rating) and q.country not in prefs.excluded_countries
                and (not prefs.tax_auto_only or q.tax_auto == "yes"))
    if q.type == TM_ETF:
        return notch(q.avg_rating) <= notch(prefs.min_rating)
    return True


def share_class_filter(quotes, pref):
    """IDs allowed by the ETF share-class preference: within a fund, keep the preferred class if it exists."""
    allowed = {q.id for q in quotes}
    if pref == "any":
        return allowed
    groups = defaultdict(list)
    for q in quotes:
        if q.type in (TM_ETF, MM_ETF) and q.fund_id:
            groups[q.fund_id].append(q)
    want_acc = pref == "acc"
    for members in groups.values():
        matching = [q for q in members if q.accumulating == want_acc]
        if matching:
            allowed -= {q.id for q in members if q not in matching}
    return allowed


def universe_quotes(market, prefs):
    """(bank and securities quotes, broker cash quotes) inside the user's universe."""
    allowed_ids = share_class_filter(market.quotes, prefs.share_class)
    products = [q for q in market.quotes if q.id in allowed_ids and universe_allows(q, prefs)]
    broker_cash = [c for c in (b.cash_quote() for b in market.brokers if b.cash_rate > 0) if universe_allows(c, prefs)]
    return products, broker_cash


# --- outputs -----------------------------------------------------------------------------------

@dataclass(frozen=True)
class Tranche:
    id: str
    date: date
    amount: float
    kind: str  # capital, savings, income, reinvest
    label: str
    certain: bool = True
    goal_key: str | None = None  # re-invested maturities stay with their goal
    parent: str | None = None  # rung key that paid out


@dataclass
class Option:
    quote: Quote | None  # None = current account at 0 %
    broker: BrokerQuote | None
    amount: float
    start: date
    end: date
    valuation: val.Valuation
    account: str
    new_account: bool
    tax: float = 0.0  # extra tax this option causes in the ladder's year context
    # Two-stage valuation (ranking only): what re-investing the payout in the best fixed-rate product until the goal
    # date adds after tax, compared with parking it in call money (the valuation's assumption).
    reinvest: float = 0.0

    @property
    def end_value(self):
        return self.valuation.end_value

    @property
    def after_tax(self):
        return self.end_value - self.tax

    @property
    def score(self):
        """What the ranking compares: value after fees and tax on the goal date, incl. the expected re-investment."""
        return self.after_tax + self.reinvest

    @property
    def type(self):
        return self.quote.type if self.quote else None

    @property
    def provider(self):
        if self.quote is None:
            return CURRENT_ACCOUNT
        return self.broker.name if self.broker else self.quote.account

    @property
    def provider_label(self):
        """Who the money really goes to (the issuer); the platform or broker is shown separately as `via`."""
        return CURRENT_ACCOUNT_LABEL if self.quote is None else self.quote.issuer

    @property
    def via(self):
        """The platform/broker the product is bought through, if it is not the issuer itself ('' otherwise)."""
        if self.quote is None:
            return ""
        return self.provider if self.provider != self.quote.issuer else ""

    @property
    def key_text(self):
        """Plain English name: the ranking's last tie-break (never depends on the language)."""
        if self.quote is None:
            return CURRENT_ACCOUNT
        return f"{self.quote.issuer} – {self.quote.name}" + (f" via {self.broker.name}" if self.broker else "")

    @property
    def label(self):
        if self.quote is None:
            return CURRENT_ACCOUNT_LABEL
        if self.broker:
            return T("%(issuer)s – %(name)s via %(broker)s", issuer=self.quote.issuer, name=quote_name(self.quote),
                     broker=self.broker.name)
        return T("%(issuer)s – %(name)s", issuer=self.quote.issuer, name=quote_name(self.quote))

    def rate_pa(self):
        return 100 * self.valuation.rate_pa(self.start, self.end)


@dataclass(frozen=True)
class Alternative:
    label: str
    type: str
    provider: str
    rate_pa: float
    end_value: float
    after_tax: float
    difference: float  # after tax, vs the chosen rung
    amount_needed: float  # to reach the chosen rung's value
    reason: str
    practically_equal: bool
    new_account: bool
    best_of_type: bool = False


@dataclass
class Rung:
    key: str
    goal_key: str
    option: Option
    status: str  # firm (bought today) or planned (later, at today's rates)
    tranche: Tranche
    end: date  # valuation end: the goal date, or the release date if re-invested
    why: str = ""
    badges: list = field(default_factory=list)
    alternatives: list = field(default_factory=list)
    broker_costs: list = field(default_factory=list)  # [(broker, fee, value, existing)]
    considered: int = 0
    risk: dict = field(default_factory=dict)
    tax: float = 0.0
    reinvested_into: str | None = None
    parked_after: bool = False  # the payout goes into a visible call-money rung (not a re-investment)
    guaranteed_value: float | None = None

    @property
    def quote(self):
        return self.option.quote

    @property
    def amount(self):
        return self.option.amount

    @property
    def end_value(self):
        return self.option.end_value

    @property
    def maturity(self):
        return self.option.valuation.maturity

    @property
    def start(self):
        return self.option.start

    @property
    def firm(self):
        """Terms are fixed: bought today, or already held."""
        return self.status in ("firm", "held")

    @property
    def held(self):
        return self.status == "held"

    @property
    def rate_pa(self):
        return self.option.rate_pa()

    @property
    def break_even(self):
        """Call money must average at least this (% p.a.) until the rung's end to beat it (the goal date, or the
        release date if the payout is re-invested or parked in its own call-money rung)."""
        if self.quote is None or self.quote.type == CALL_MONEY:
            return None
        return self.rate_pa


@dataclass
class GoalPlan:
    goal: Goal
    key: str
    due: date
    target: float
    rungs: list = field(default_factory=list)
    value: float = 0.0  # expected value on the goal date, before tax
    tax: float = 0.0
    shortfall: float = 0.0
    monthly_needed: float = 0.0  # earmarked for this goal, parked in call money
    is_reserve: bool = False
    guaranteed: float | None = None  # planned payments: value at 0 % floating interest
    full_by: date | None = None
    expected: float | None = None  # planned payments: value if rates stay unchanged
    floating_risk: float = 0.0  # value change if call-money rates fall 1 pp
    locked: float = 0.0  # value from firm fixed-rate rungs bought today

    @property
    def after_tax(self):
        return self.value - self.tax

    @property
    def on_track(self):
        if self.is_reserve:
            return (self.guaranteed or 0) >= float(self.goal.amount) - 0.01
        return self.after_tax >= float(self.goal.amount) - 0.5

    @property
    def final_rungs(self):
        return [r for r in self.rungs if r.reinvested_into is None]

    @property
    def held_count(self):
        """Investments for this goal the user already made (recorded under "Track goals")."""
        return sum(1 for r in self.rungs if r.held)

    @property
    def invested(self):
        """Money put in from outside (capital, savings, income, earlier purchases); re-investments excluded."""
        return sum(r.amount for r in self.rungs if r.tranche.kind != "reinvest")

    @property
    def interest_after_tax(self):
        """Interest and gains this plan earns, after fees and tax: until the goal date, or for goals without a
        date (buffer) over the valuation window UNDATED_HORIZON_DAYS. (Their `value` is the principal only.)"""
        return sum(r.end_value for r in self.final_rungs) - self.invested - self.tax

    def sources(self):
        """Money in by source (only external tranches; re-investments are internal)."""
        out = defaultdict(float)
        for r in self.rungs:
            if r.tranche.kind != "reinvest":
                out[r.tranche.label if r.tranche.kind in ("income", "held") else r.tranche.kind] += r.amount
        return dict(out)


@dataclass(frozen=True)
class CalendarItem:
    date: date
    label: str
    amount: float | None = None
    kind: str = "info"  # buy, payout, goal, payment, tax, income
    source: str = ""  # where the money comes from (starting capital, which months' savings, a one-time payment, …)


@dataclass
class Ladder:
    goals: list
    reserves: list
    accounts_existing: list
    accounts_new: list
    tax: tax.TaxReport
    calendar: list
    ledger: list  # [(date, label, amount, balance)] of the current account
    ledger_ok: bool
    warnings: list
    as_of: date
    free: list  # [(date, label, amount)] money not needed for any goal
    monthly_needed_all: float = 0.0
    considered: int = 0
    rate_assumption: str = "constant"  # rates for future investments: constant or forward
    curve_custom: bool = False  # an edited yield curve was used
    scenario: bool = False  # a rate scenario (planner.rate_risk) applies on top of the assumption

    @property
    def text_mode(self):
        """Rate basis for texts (planned_basis): the assumption, or "scenario"."""
        return SCENARIO if self.scenario else self.rate_assumption

    @property
    def all_on_track(self):
        return all(g.on_track for g in self.goals + self.reserves)

    @property
    def on_track_count(self):
        return sum(1 for g in self.goals if g.on_track)

    @property
    def rungs(self):
        return [r for g in self.goals + self.reserves for r in g.rungs]

    @property
    def free_total(self):
        return sum(a for _, _, a in self.free)

    @property
    def interest_total(self):
        """Interest earned for all goals and planned payments, after fees and tax (vs. 0 % in the current account)."""
        return sum(p.interest_after_tax for p in self.goals + self.reserves)

    @property
    def invested_total(self):
        return sum(p.invested for p in self.goals + self.reserves)

    @property
    def call_money(self):
        for r in self.rungs:
            if r.quote and r.quote.type == CALL_MONEY:
                return r.quote
        return None


# --- the planner -------------------------------------------------------------------------------

class _Planner:
    def __init__(self, market, prefs, profile, today, cash_rate_hint=0.0, preopened=(), closed=False):
        self.market, self.prefs, self.profile, self.today = market, prefs, profile, today
        self.curve = rate_model(market, prefs, today)
        # Accounts the plan opens anyway (found in an earlier pass, see build_ladder): they count as existing from the
        # start, so the new-account hurdle doesn't depend on which goal happens to be decided first.
        self.opened = list(preopened)
        self.closed = closed  # no new accounts beyond `preopened` (the account set is decided for the whole plan)
        self.rejected = defaultdict(float)  # new accounts the hurdle turned down: account -> summed gain (candidates)
        self.held_accounts = set()  # accounts of investments the user already holds
        self.balances = defaultdict(list)  # insurance/cap key -> [(start, end, amount)]
        self.income_by_year = defaultdict(float)  # committed taxable income (for after-tax ranking)
        self.events = []
        products, broker_cash = universe_quotes(market, prefs)
        self.quotes = self._prune(products) + broker_cash
        # Typical call-money rate: the median of all bank call-money offers in the data. Offer rates fall back to
        # it after their rate guarantee (valuation.call_money_cash); parked payouts earn it from the start.
        cm_rates = sorted(q.yield_pa for q in market.quotes if q.type == CALL_MONEY and not is_broker_cash(q))
        self.cm_market = (cm_rates[len(cm_rates) // 2] if len(cm_rates) % 2
                          else (cm_rates[len(cm_rates) // 2 - 1] + cm_rates[len(cm_rates) // 2]) / 2) if cm_rates else None
        self.considered = len(self.quotes)
        self.cash = val.Cash(0.0, "Call money", True)
        self.parking_quote = None
        self._reinvest_cache = {}
        self.update_parking()

    # accounts
    @property
    def existing(self):
        return set(self.prefs.my_brokers) | set(self.opened) | self.held_accounts | {CURRENT_ACCOUNT}

    def can_open(self):
        if self.closed:
            return False
        cap = self.prefs.max_accounts
        return cap is None or len(set(self.prefs.my_brokers) | set(self.opened)) < cap

    def open(self, account):
        if account not in self.existing:
            self.opened.append(account)
            self.update_parking()

    def update_parking(self):
        """Payouts are parked at the best call-money rate the user can actually use: at an account they
        have (or the plan opened). If there is none yet, the best offer overall (it would be opened)."""
        cms = [q for q in self.quotes if q.type == CALL_MONEY]
        usable = [q for q in cms if q.account in self.existing]
        pool = usable or (cms if self.can_open() else [])
        best = max(pool, key=lambda q: (val.effective(q.yield_pa, q.payouts_per_year), q.id), default=None)
        self.parking_quote = best
        if best:
            # Payouts go into an account the user already has: no new-customer rate, the typical rate at most.
            rate = min(best.yield_pa, self.cm_market) if self.cm_market is not None else best.yield_pa
            self.cash = val.Cash(val.effective(rate, best.payouts_per_year), best.tax_institution,
                                 best.tax_auto == "yes", self.curve)

    # filters
    @staticmethod
    def _prune(quotes):
        """Keep what can matter: per deposit term and for call money the best offers by rate (overall,
        with automatic tax deduction and with low minimums); all Bunds and ETFs."""
        keep, groups = [], defaultdict(list)
        for q in quotes:
            if q.type == FIXED_DEPOSIT:
                groups[("fd", q.term_months)].append(q)
            elif q.type == CALL_MONEY:
                groups[("cm",)].append(q)
            else:
                keep.append(q)
        for items in groups.values():
            by_rate = sorted(items, key=lambda q: (-q.yield_pa, q.id))
            chosen = by_rate[:6] + [q for q in by_rate if q.tax_auto == "yes"][:3] \
                + [q for q in by_rate if q.min_amount <= 1000][:3]
            keep += list({q.id: q for q in chosen}.values())
        return sorted(keep, key=lambda q: q.id)

    def _cap_key(self, q):
        return f"cap:{q.id}" if q.max_amount is not None else None

    def _balance_ok(self, key, start, end, amount, limit):
        if key is None or limit is None:
            return True
        intervals = self.balances[key] + [(start, end, amount)]
        points = {start} | {s for s, e, _ in intervals if start <= s <= end}
        return all(sum(a for s, e, a in intervals if s <= p < e or (s == p == e)) <= limit + 0.01 for p in points)

    def quote_ok(self, q, start, end, amount):
        if amount < q.min_amount:
            return False
        if q.max_amount is not None and not self._balance_ok(self._cap_key(q), start, end, amount, q.max_amount):
            return False
        if q.type in (FIXED_DEPOSIT, CALL_MONEY):
            hold_until = val.add_months(start, q.term_months) if q.type == FIXED_DEPOSIT else end
            if not self._balance_ok(f"ins:{q.issuer}", start, hold_until, amount, q.insurance_limit or 100000.0):
                return False
        if q.type == FIXED_DEPOSIT:
            return val.add_months(start, q.term_months) <= end
        if q.type in (BUND, TM_ETF):
            return q.maturity is not None and start + timedelta(days=MIN_TERM_DAYS) <= q.maturity <= end
        return True

    def commit_balance(self, option, end):
        q = option.quote
        if q is None:
            return
        if q.max_amount is not None:
            self.balances[self._cap_key(q)].append((option.start, end, option.amount))
        if q.type in (FIXED_DEPOSIT, CALL_MONEY):
            hold_until = val.add_months(option.start, q.term_months) if q.type == FIXED_DEPOSIT else end
            self.balances[f"ins:{q.issuer}"].append((option.start, hold_until, option.amount))

    # valuation
    def bonus_ok(self, q):
        """New-customer bonuses don't apply at an account the user already has (a broker they named or an investment
        they hold). Accounts the plan opens itself are new, so their bonus counts."""
        return q.target_customer != "new" or q.account not in set(self.prefs.my_brokers) | self.held_accounts

    def ctx(self, guarantee=False):
        return val.Context(self.today, self.cash, self.curve, self.market.estr, guarantee,
                           call_money_market=self.cm_market)

    def value(self, q, amount, start, end, broker, source, firm=True, guarantee=False):
        ctx = self.ctx(guarantee)
        custody = months_of_saving(start, end) if broker and broker.name not in self.existing else 0
        if q.type == CALL_MONEY:
            return val.call_money(q, amount, start, end, ctx, source, firm, bonus=self.bonus_ok(q))
        if q.type == FIXED_DEPOSIT:
            return val.fixed_deposit(q, amount, start, end, ctx, source, firm)
        if q.type == BUND:
            return val.bund(q, amount, start, end, ctx, source, broker, custody, firm)
        if q.type == TM_ETF:
            return val.tm_etf(q, amount, start, end, ctx, source, broker, custody, firm)
        return val.mm_etf(q, amount, start, end, ctx, source, broker, custody, firm)

    def quick_value(self, q, amount, start, end, broker, guarantee=False):
        """Closed-form pre-screen (no tax events): close to the exact value, used to shortlist."""
        t_end = val.years(start, end)
        ctx = self.ctx(guarantee)

        def cash_growth(when):  # parked from `when` until the horizon
            return 1.0 if guarantee or when >= end else self.cash.growth(when, end)

        fee = val.order_fee(broker, amount) if broker else 0.0
        if q.type == CALL_MONEY:
            if guarantee:
                return amount
            return amount * val.call_money_cash(q, start, ctx, bonus=self.bonus_ok(q)).growth(start, end)
        if q.type == FIXED_DEPOSIT:
            maturity = val.add_months(start, q.term_months)
            t = val.years(start, maturity)
            rate = val.deposit_rate_at(q, start, ctx)
            g = (1 + rate / 100 * t) if q.term_months < 12 else (1 + val.effective(rate, q.payouts_per_year)) ** t
            return amount * g * cash_growth(maturity)
        if q.type == BUND:
            t = val.years(start, q.maturity)
            y = val.bund_yield_at(q, start, ctx)
            hs = val.HALF_SPREAD["bund"] * q.price / 100 / max(t, 0.1)
            return (amount - fee) * (1 + y / 100 - hs) ** t * cash_growth(q.maturity)
        if q.type == TM_ETF:
            t = val.years(start, q.maturity)
            y = val.tm_etf_yield_at(q, start, ctx)
            return (amount - fee) / (1 + val.HALF_SPREAD["tm_etf"]) * (1 + y / 100 - q.ter_pa / 100) ** t \
                * cash_growth(q.maturity)
        y = (self.market.estr - q.ter_pa) / 100
        g = self.curve.growth(math.log(1 + y), start, end, floor=False) if self.curve.active else (1 + y) ** t_end
        return (amount - 2 * fee) * g * (1 - 2 * val.HALF_SPREAD["mm_etf"])

    def _brokers_for(self, q, amount):
        """Cheapest existing and cheapest new broker for this order (all brokers trade every product)."""
        brokers = [b for b in self.market.brokers if q.type != BUND or amount >= b.min_bond_order]
        existing = [b for b in brokers if b.name in self.existing]
        new = [b for b in brokers if b.name not in self.existing]
        key = lambda b: (val.order_fee(b, amount) + (b.custody_month * 12 if b.name not in self.existing else 0), b.name)
        return [x for x in (min(existing, key=key, default=None), min(new, key=key, default=None)) if x]

    def options(self, goal, start, end, amount, source, types, guarantee=False, firm=True, exact=EXACT_CANDIDATES):
        shortlist = []
        for q in self.quotes:
            if q.type not in types or (guarantee and q.type not in RESERVE_TYPES):
                continue
            if not self.quote_ok(q, start, end, amount):
                continue
            if q.is_security:
                for b in self._brokers_for(q, amount):
                    shortlist.append((self.quick_value(q, amount, start, end, b, guarantee), q, b))
            else:
                shortlist.append((self.quick_value(q, amount, start, end, None, guarantee), q, None))
        shortlist.sort(key=lambda x: (-x[0], x[1].id, x[2].name if x[2] else ""))
        # Exact valuation for the best few, plus the best per type and per existing account (fair alternatives).
        picked, seen_types, seen_existing = [], set(), set()
        for score, q, b in shortlist:
            account = b.name if b else q.account
            pair = (q.type, account)
            take = len(picked) < exact or q.type not in seen_types or (account in self.existing and pair not in seen_existing)
            if take:
                picked.append((q, b))
                seen_types.add(q.type)
                if account in self.existing:
                    seen_existing.add(pair)
        out = [Option(None, None, amount, start, end, val.Valuation(amount, amount, 0.0, None, amount),
                      CURRENT_ACCOUNT, False)]
        for q, b in picked:
            v = self.value(q, amount, start, end, b, source, firm, guarantee)
            account = b.name if b else q.account
            out.append(Option(q, b, amount, start, end, v, account, account not in self.existing))
        for o in out:
            o.tax = tax.incremental_by_year(self.income_by_year, o.valuation.events, self.profile)
            if not guarantee and goal.earliest_date is not None:
                o.reinvest = self.reinvest_uplift(o, end, types)
        return out, len(shortlist)

    def _reinvest_growth(self, release, end, types, principal):
        """Best growth factor from `release` to `end` for a payout re-invested in a fixed-rate product (quick
        valuation at the rates assumed for `release`), at least call money (parking). Cached per date pair."""
        key = (release, end, types, round(principal, -2))
        if key not in self._reinvest_cache:
            best = self.cash.growth(release, end)
            for q in self.quotes:
                if q.type not in types or q.type not in (FIXED_DEPOSIT, BUND, TM_ETF):
                    continue
                if not self.quote_ok(q, release, end, principal):
                    continue
                brokers = self._brokers_for(q, principal) if q.is_security else [None]
                for b in brokers[:1]:
                    best = max(best, self.quick_value(q, principal, release, end, b) / principal)
            self._reinvest_cache[key] = best
        return self._reinvest_cache[key]

    def reinvest_uplift(self, option, end, types):
        """Two-stage valuation: a payout that comes back at least REINVEST_GAP_DAYS before the goal date is
        re-invested in the simulation, so the ranking counts the best fixed-rate re-investment instead of call
        money. Approximation: one re-investment, quick valuation, tax at the user's marginal position."""
        v = option.valuation
        if option.quote is None or option.type in (CALL_MONEY, MM_ETF) or v.maturity is None:
            return 0.0
        release = val.add_business_days(v.maturity, 2)
        principal = v.value_at_maturity
        if (end - release).days < REINVEST_GAP_DAYS or principal <= 0:
            return 0.0
        extra = principal * (self._reinvest_growth(release, end, types, principal) - self.cash.growth(v.maturity, end))
        if extra <= 0.005:
            return 0.0
        income = dict(self.income_by_year)
        for e in v.events:
            income[e.date.year] = income.get(e.date.year, 0.0) + e.amount
        return extra - tax.incremental_by_year(income, [tax.IncomeEvent(end, extra, "", True, "", "interest")],
                                               self.profile)

    @staticmethod
    def rank_key(o):
        q = o.quote
        return (
            -round(o.score, 2),
            notch(q.rating or q.avg_rating) if q else 99,
            o.new_account,
            not (q and q.tax_auto == "yes"),
            not (q and q.country == "DE"),
            o.key_text,
        )

    def choose(self, goal, start, end, amount, source, types, guarantee=False):
        opts, considered = self.options(goal, start, end, amount, source, types, guarantee)
        ranked = sorted(opts, key=self.rank_key)
        existing = [o for o in ranked if not o.new_account]
        new = [o for o in ranked if o.new_account] if self.can_open() else []
        best_existing = existing[0] if existing else None
        best_new = new[0] if new else None
        chosen = best_existing
        if best_new and (best_existing is None or best_new.score - best_existing.score >= self.prefs.hurdle):
            chosen = best_new
        elif best_new and best_existing and best_new.score > best_existing.score:
            self.rejected[best_new.account] += best_new.score - best_existing.score
        return chosen, ranked, best_existing, best_new, considered

    def park(self, start, end, amount, source):
        """A payout parked until the goal date at the parking account (the same call-money offer the valuation
        assumes for payouts, so the plan's value doesn't change). None if that account can't take it."""
        q = self.parking_quote
        if q is None or not self.quote_ok(q, start, end, amount):
            return None
        v = val.call_money(q, amount, start, end, self.ctx(), source, True, guarantee_months=0)
        o = Option(q, None, amount, start, end, v, q.account, q.account not in self.existing)
        o.tax = tax.incremental_by_year(self.income_by_year, o.valuation.events, self.profile)
        return o

    def commit(self, option, end, firm=True):
        if option.quote is None:
            return
        self.open(option.account)
        self.commit_balance(option, end)
        for e in option.valuation.events:
            self.income_by_year[e.date.year] += e.amount
        self.events += option.valuation.events


# --- helpers -----------------------------------------------------------------------------------

def _types_for(goal, start, due, prefs_min_rung, amount, is_reserve):
    if is_reserve:
        return RESERVE_TYPES
    if goal.earliest_date is None:
        return ALLOWED_INSTRUMENTS[LIQUID]
    if (due - start).days < PARK_DAYS:
        return frozenset({CALL_MONEY})
    return ALLOWED_INSTRUMENTS[goal.liquidity]


def _why(chosen, ranked, best_existing, best_new, end, prefs, considered):
    parts = [T("Highest value after fees and tax on %(date)s among %(n)s options in our data: €%(value)s from "
               "€%(amount)s (€%(after_tax)s after tax).", date=f"{end:%d %b %Y}", n=str(considered),
               value=f"{chosen.end_value:,.2f}", amount=f"{chosen.amount:,.2f}", after_tax=f"{chosen.after_tax:,.2f}")]
    if chosen.reinvest > 0.005:
        parts.append(T("Includes about €%(amount)s from re-investing the payout at a fixed rate until the goal date "
                       "(instead of call money).", amount=f"{chosen.reinvest:,.2f}"))
    gain = best_new.score - best_existing.score if best_new and best_existing else 0
    if chosen is best_existing and best_new is not None and gain > 0.005:
        parts.append(T("A new account (%(account)s) would add only €%(gain)s, below your €%(hurdle)s hurdle.",
                       account=best_new.account, gain=f"{gain:,.2f}", hurdle=f"{prefs.hurdle:,.0f}"))
    return join_lazy(" ", parts)


def _alternatives(chosen, ranked, best_existing, best_new, prefs, can_open):
    out, seen = [], {chosen.quote.id if chosen.quote else None}
    years_ = max(val.years(chosen.start, chosen.end), 1 / 12)
    for o in ranked:
        if o.quote is None or o.quote.id in seen:
            continue
        seen.add(o.quote.id)
        diff = o.score - chosen.score  # incl. the expected re-investment (two-stage valuation)
        equal = abs(diff) / max(chosen.amount, 1) / years_ * 100 < PRACTICALLY_EQUAL_PP
        if diff > 0.005 and o.new_account and not can_open:
            reason = T("your account limit is reached")
        elif diff > 0.005 and o.new_account:
            reason = T("needs a new account and adds only €%(gain)s (hurdle €%(hurdle)s)", gain=f"{diff:,.2f}",
                       hurdle=f"{prefs.hurdle:,.0f}")
        elif equal:
            reason = T("practically equal (< 0.05 pp a year)")
        else:
            reason = T("€%(amount)s less after fees and tax", amount=f"{-diff:,.2f}")
        needed = chosen.amount * chosen.end_value / o.end_value if o.end_value > 0 else 0.0
        out.append(Alternative(o.label, TYPE_LABELS[o.type], o.provider_label, o.rate_pa(), o.end_value, o.after_tax, diff,
                               needed, reason, equal, o.new_account))
    # At most MAX_ALTERNATIVES. If the best ones are all of the chosen product's type, the last slot goes
    # to the best offer of another type, so the user still sees one cross-type comparison.
    top = out[:MAX_ALTERNATIVES]
    chosen_type = code_of(TYPE_LABELS[chosen.type])
    if top and all(code_of(a.type) == chosen_type for a in top):
        other = next((a for a in out[MAX_ALTERNATIVES:] if code_of(a.type) != chosen_type), None)
        if other is not None:
            top[-1] = replace(other, best_of_type=True)
    return top


SCENARIO = "scenario"  # pseudo mode for texts: a rate scenario applies on top of the assumption


def planned_basis(mode):
    if mode == SCENARIO:
        return T("at your rate scenario's rates")
    return T("at forward rates") if mode == "forward" else T("at today's rates")


def _badges(rung, goal, mode="constant"):
    o, q = rung.option, rung.option.quote
    badges = []
    if rung.held:
        badges.append(("info", T("You hold this since %(date)s", date=f"{rung.start:%d %b %Y}")))
    if rung.status == "planned":
        badges.append(("planned", T("Planned for %(month)s %(basis)s (not locked)", month=f"{rung.start:%b %Y}",
                                    basis=planned_basis(mode))))
    if o.new_account:
        badges.append(("new", T("New account: %(account)s", account=o.account)))
    if q is None:
        return badges
    if q.type in (FIXED_DEPOSIT, CALL_MONEY):
        if q.tax_auto != "yes":
            badges.append(("tax", T("Tax return needed") if q.tax_auto == "no"
                           else T("Tax deduction unknown: tax return likely")))
        badges.append(("info", insurance_text(q) or T("Deposit insurance %(country)s up to €%(limit)s",
                                                      country=q.country or "?",
                                                      limit=f"{int(q.insurance_limit or 100000):,}")))
    if q.type == CALL_MONEY:
        badges.append(("info", T("Variable rate: offer rate for its guarantee period, then the typical market rate, "
                                 "following the forward curve") if mode == "forward" else
                       T("Variable rate: offer rate for its guarantee period, then the typical market rate")))
        if q.sample:
            badges.append(("warn", T("Sample conditions, not verified")))
        if q.target_customer != "all":
            badges.append(("info", T("Rate for new customers only") if q.target_customer == "new"
                           else T("Rate for new money only")))
        if o.valuation.bonus_until is not None:
            badges.append(("info", T("Bonus rate %(rate)s %% until %(date)s included", rate=f"{q.promo_yield_pa:.2f}",
                                     date=f"{o.valuation.bonus_until:%d %b %Y}")))
        elif q.promo_yield_pa and q.promo_yield_pa > q.yield_pa:
            badges.append(("info", T("Bonus rate %(rate)s %% not included (account you already have, or the bonus "
                                     "has ended)", rate=f"{q.promo_yield_pa:.2f}")))
    if q.type == MM_ETF:
        badges.append(("info", T("Sale settles in 2 business days (T+2)")))
        if q.replication == "synthetic":
            badges.append(("risk", T("Synthetic (swap-based) replication")))
    if q.type == TM_ETF:
        if q.avg_rating:
            badges.append(("info", T("Average rating %(rating)s", rating=q.avg_rating)))
        if q.yield_as_of:
            badges.append(("warn", T("Fund yield as of %(date)s", date=f"{q.yield_as_of:%d %b %Y}")))
    if o.broker and not o.broker.verified:
        badges.append(("warn", T("%(broker)s conditions not verified", broker=o.broker.name)))
    return badges


def _risk(planner, rung, goal, due):
    """Two-sided risk (plan §1.9): bonds repriced at +1/+2 pp for an early sale; ETFs via duration."""
    q, o = rung.quote, rung.option
    if q is None or q.type not in (BUND, TM_ETF) or rung.maturity is None:
        return {}
    sale = o.start + (rung.maturity - o.start) / 2
    if q.type == BUND:
        nominal = getattr(o.valuation, "nominal", 0.0)
        y = o.valuation.yield_used or q.yield_pa
        y_sale = y + planner.curve.shift(q.maturity, o.start, sale)
        shocks = {s: val.bund_shock_loss(q, nominal, sale, y_sale, s) for s in (1, 2)}
    else:
        remaining = max(0.0, (q.duration or val.years(o.start, q.maturity)) - val.years(o.start, sale))
        shocks = {s: val.etf_shock_loss(o.amount, remaining, s) for s in (1, 2)}
    return {"sale_date": sale, "shock_1": shocks[1], "shock_2": shocks[2],
            "held": goal.liquidity == LOCKED}


def _tranches(budget, cashflows, goals_due, today, extra_monthly):
    """Capital today; monthly savings invested quarterly and before each goal date; incomes on their date."""
    out = []
    if float(budget.starting_capital) > 0:
        out.append(Tranche("capital", today, float(budget.starting_capital), "capital", T("Money available now")))
    last_due = max([d for d in goals_due if d] + [today + timedelta(days=UNDATED_HORIZON_DAYS)])
    dates = saving_dates(today, last_due, getattr(budget, "savings_anchor", None))
    flush = {k for k, d in enumerate(dates) for due in goals_due if due and d <= due
             and (k + 1 >= len(dates) or dates[k + 1] > due)}
    monthly = float(budget.monthly_savings) + extra_monthly
    pot, first = 0.0, None
    for k, d in enumerate(dates):
        pot += monthly
        first = first or d
        if pot > 0.005 and ((k + 1) % SWEEP_MONTHS == 0 or k in flush or k == len(dates) - 1):
            # Name the months whose savings this tranche collects, e.g. "Monthly savings Nov 2026 – Jan 2027".
            if first == d:
                months = f"{d:%b %Y}"
            elif first.year == d.year:
                months = f"{first:%b} – {d:%b %Y}"
            else:
                months = f"{first:%b %Y} – {d:%b %Y}"
            out.append(Tranche(f"sav-{d.isoformat()}", d, pot, "savings", T("Monthly savings %(months)s", months=months)))
            pot, first = 0.0, None
    for i, c in enumerate(cashflows):
        if c.amount > 0:
            when = max(c.date, today)
            out.append(Tranche(f"inc-{i}", when, float(c.amount), "income", c.label or "Planned income",
                               certain=getattr(c, "certain", True)))
    return out


# --- simulation --------------------------------------------------------------------------------

def _simulate(goals, budget, cashflows, market, prefs, profile, today, targets, extra_monthly=0.0, fast=False,
              holdings=(), accounts=(), closed=False):
    planner = _Planner(market, prefs, profile, today, preopened=accounts, closed=closed)
    reserves = [Goal(name=c.label or "Planned payment", amount=-c.amount, earliest_date=c.date, target_date=c.date,
                     liquidity=LIQUID, priority=0, id=getattr(c, "id", None)) for c in cashflows if c.amount < 0]
    plans = []
    for i, g in enumerate(reserves):
        due = max(today, g.earliest_date - timedelta(days=RESERVE_LEAD_DAYS))
        plans.append(GoalPlan(g, f"p{i}", due, float(g.amount), is_reserve=True))
    for g in goals:
        key = f"g{g.id if g.id is not None else len(plans)}"
        plans.append(GoalPlan(g, key, g.earliest_date or today, float(g.amount) + targets.get(key, 0.0)))
    by_key = {p.key: p for p in plans}
    covered = {p.key: 0.0 for p in plans}
    pending = {}  # parent rung key -> parking estimate of its payout (until it is re-invested)

    def remaining(p):
        return p.target - covered[p.key]

    tranches = _tranches(budget, cashflows, [p.due for p in plans if p.goal.earliest_date], today, extra_monthly)
    queue = [(t.date, n, t) for n, t in enumerate(tranches)]
    heapq.heapify(queue)
    counter = len(queue)
    free = []
    rung_no = defaultdict(int)

    def deficit(now, below_priority, certain=True):
        """How much of the current tranche must stay with higher-priority goals (room logic). Goals that
        may not use this tranche (uncertain income vs essential goals and payments) don't reserve it."""
        def deadline(p):
            return p.due if p.goal.earliest_date else date.max

        protected = sorted((p for p in plans if p.goal.priority < below_priority and remaining(p) > 0.005
                            and deadline(p) >= now and (certain or p.goal.priority > 1)), key=deadline)
        if not protected:
            return 0.0
        future = sorted((t.date, t.amount) for _, _, t in queue if t.certain and t.goal_key is None and t.date > now)
        worst, need = 0.0, 0.0
        for p in protected:
            need += remaining(p)
            supply = sum(a for d, a in future if d <= deadline(p))
            worst = max(worst, need - supply)
        return worst

    def invest(plan, tranche, amount_cap, need):  # returns (chosen, ranked, be, bn, considered, source, end, types)
        goal = plan.goal
        start = tranche.date
        dated = goal.earliest_date is not None
        end = plan.due if dated else today + timedelta(days=UNDATED_HORIZON_DAYS)
        guarantee = plan.is_reserve
        types = _types_for(goal, start, plan.due, prefs.min_rung, amount_cap, plan.is_reserve)
        source = f"{plan.key}-r{rung_no[plan.key]}"
        if not dated:
            amount = min(amount_cap, need)
            chosen, ranked, be, bn, considered = planner.choose(goal, start, end, amount, source, types, guarantee)
        else:
            amount = min(amount_cap, need)
            chosen, ranked, be, bn, considered = planner.choose(goal, start, end, amount, source, types, guarantee)
            for _ in range(3):  # size the chosen product to the remaining need
                factor = chosen.end_value / chosen.amount if chosen.amount > 0 else 1.0
                target_amount = min(amount_cap, need / factor if factor > 0 else need)
                if abs(target_amount - chosen.amount) < 0.01:
                    break
                v = planner.value(chosen.quote, target_amount, start, end, chosen.broker, source, True, guarantee) \
                    if chosen.quote else val.Valuation(target_amount, target_amount, 0.0, None, target_amount)
                if chosen.quote and not planner.quote_ok(chosen.quote, start, end, target_amount):
                    break
                chosen = replace(chosen, amount=target_amount, valuation=v)
        if chosen.quote and chosen.type != CALL_MONEY and chosen.amount < prefs.min_rung and types != frozenset({CALL_MONEY}):
            return invest_types(plan, tranche, amount_cap, need, frozenset({CALL_MONEY}))
        return chosen, ranked, be, bn, considered, source, end, types

    def invest_types(plan, tranche, amount_cap, need, types):
        goal = plan.goal
        start = tranche.date
        dated = goal.earliest_date is not None
        end = plan.due if dated else today + timedelta(days=UNDATED_HORIZON_DAYS)
        source = f"{plan.key}-r{rung_no[plan.key]}"
        amount = min(amount_cap, need)
        chosen, ranked, be, bn, considered = planner.choose(goal, start, end, amount, source, types, plan.is_reserve)
        if dated and chosen.end_value > 0:
            amount = min(amount_cap, need * chosen.amount / chosen.end_value)
            chosen, ranked, be, bn, considered = planner.choose(goal, start, end, amount, source, types, plan.is_reserve)
        return chosen, ranked, be, bn, considered, source, end, types

    def commit(plan, tranche, chosen, ranked, be, bn, considered, source, end, types):
        goal = plan.goal
        status = "firm" if tranche.date <= today else "planned"
        maturity = chosen.valuation.maturity
        release = val.add_business_days(maturity, 2) if maturity is not None else None
        reinvest = (goal.earliest_date is not None and not plan.is_reserve and release is not None
                    and (plan.due - release).days >= VISIBLE_PARKING_MIN_DAYS)
        # Short gaps (< PARK_DAYS) only allow call money: the payout is parked, not re-invested.
        parked = reinvest and (plan.due - release).days < PARK_DAYS
        rung_end = end
        why, alternatives = "", []
        if not fast:
            # Compare like with like: every option (the chosen one too) at the final amount, valued on the goal
            # date (payouts parked in call money), before the chosen one is split for re-investment.
            opts, considered = planner.options(goal, chosen.start, end, chosen.amount, "alt", types, plan.is_reserve)
            ranked = sorted(opts, key=planner.rank_key)
            reference = next((o for o in ranked if o.quote == chosen.quote and o.broker == chosen.broker), chosen)
            existing = [o for o in ranked if not o.new_account]
            new = [o for o in ranked if o.new_account]
            why = _why(reference, ranked, existing[0] if existing else None, new[0] if new else None, end, prefs,
                       considered)
            alternatives = _alternatives(reference, ranked, None, None, prefs, planner.can_open())
        if reinvest:
            rung_end = release
            v = planner.value(chosen.quote, chosen.amount, chosen.start, rung_end, chosen.broker, source, True,
                              plan.is_reserve)
            # Conservative placeholder until the payout is re-invested: parked in call money from the release date.
            parking_estimate = v.end_value * planner.cash.growth(rung_end, plan.due)
            chosen = replace(chosen, end=rung_end, valuation=v)
        rung = Rung(source, plan.key, chosen, status, tranche, rung_end, considered=considered, why=why,
                    alternatives=alternatives, parked_after=parked)
        planner.commit(chosen, rung_end)
        rung_no[plan.key] += 1
        plan.rungs.append(rung)
        if reinvest:
            nonlocal counter
            label = (T("Parked in call money from %(type)s", type=TYPE_LABELS[chosen.type]) if parked
                     else T("Re-invested from %(type)s", type=TYPE_LABELS[chosen.type]))
            child = Tranche(f"re-{source}", rung_end, chosen.end_value, "reinvest", label, True, plan.key, source)
            heapq.heappush(queue, (child.date, counter, child))
            counter += 1
            pending[source] = parking_estimate
            covered[plan.key] += parking_estimate
        elif goal.earliest_date is None:
            covered[plan.key] += chosen.amount
        else:
            covered[plan.key] += chosen.end_value
        return rung

    def commit_held(plan, h):
        """An investment the user already holds: a fixed rung for its goal; its payout comes back on maturity."""
        nonlocal counter
        broker = None if h.type == FIXED_DEPOSIT else BrokerQuote(h.account, verified=True)
        q = Quote(id=h.product_id or f"held-{h.id}", type=h.type, name=h.name, issuer=h.issuer,
                  platform=h.account if h.type == FIXED_DEPOSIT else "exchange", yield_pa=h.rate, maturity=h.maturity,
                  tax_auto="yes" if h.tax_auto else "no", insured=h.type == FIXED_DEPOSIT,
                  insurance_note=HELD_INSURANCE_NOTE if h.type == FIXED_DEPOSIT else "")
        source = f"{plan.key}-r{rung_no[plan.key]}"
        inst = q.tax_institution if broker is None else h.account
        events = [tax.IncomeEvent(h.maturity, h.payout - h.amount, inst, h.tax_auto, source,
                                  "interest" if h.type == FIXED_DEPOSIT else "gain", True)]
        dated = plan.goal.earliest_date is not None
        due = plan.due if dated else today + timedelta(days=UNDATED_HORIZON_DAYS)
        release = val.add_business_days(h.maturity, 2)
        reinvest = dated and not plan.is_reserve and (due - release).days >= VISIBLE_PARKING_MIN_DAYS
        parked = reinvest and (due - release).days < PARK_DAYS
        if reinvest:
            rung_end, end_value = release, h.payout
        elif h.maturity < due:
            rung_end, end_value = due, h.payout * planner.cash.growth(h.maturity, due)
        else:  # matures after the goal date: shown as is (the goal then waits for the payout)
            rung_end, end_value = h.maturity, h.payout
        v = val.Valuation(end_value, h.amount, 0.0, h.maturity, h.payout, events,
                          [(h.maturity, T("%(type)s matures", type=TYPE_LABELS[h.type]), h.payout)], yield_used=h.rate)
        option = Option(q, broker, h.amount, h.start, rung_end, v, h.account, False)
        tranche = Tranche(f"held-{h.id}", h.start, h.amount, "held", T("Already invested"))
        rung = Rung(source, plan.key, option, "held", tranche, rung_end,
                    why=T("You bought this on %(date)s; payout as expected at purchase.", date=f"{h.start:%d %b %Y}"),
                    parked_after=parked)
        planner.held_accounts.add(h.account)
        if h.type == FIXED_DEPOSIT:
            planner.balances[f"ins:{q.issuer}"].append((today, h.maturity, h.amount))
        for e in events:
            planner.income_by_year[e.date.year] += e.amount
        planner.events += events
        rung_no[plan.key] += 1
        plan.rungs.append(rung)
        if reinvest:
            child = Tranche(f"re-{source}", release, h.payout, "reinvest",
                            T("Parked in call money from %(type)s", type=TYPE_LABELS[h.type]) if parked
                            else T("Re-invested from %(type)s", type=TYPE_LABELS[h.type]),
                            True, plan.key, source)
            heapq.heappush(queue, (child.date, counter, child))
            counter += 1
            pending[source] = h.payout * planner.cash.growth(release, due)
            covered[plan.key] += pending[source]
        else:
            covered[plan.key] += end_value if dated else h.amount

    reserve_keys = {c.id: f"p{i}" for i, c in enumerate(c for c in cashflows if c.amount < 0) if c.id is not None}
    for h in holdings:
        key = f"g{h.goal_id}" if h.goal_id is not None else reserve_keys.get(h.cashflow_id)
        if key in by_key:
            commit_held(by_key[key], h)
        else:  # its goal is done or gone: the payout is free money on maturity
            t = Tranche(f"held-{h.id}", max(h.maturity, today), h.payout, "income", f"Payout: {h.name}")
            heapq.heappush(queue, (t.date, counter, t))
            counter += 1

    while queue:
        _, _, tranche = heapq.heappop(queue)
        if tranche.goal_key:  # a maturity coming back: re-invest it for the same goal
            plan = by_key[tranche.goal_key]
            parent = next(r for r in plan.rungs if r.key == tranche.parent)
            types = _types_for(plan.goal, tranche.date, plan.due, prefs.min_rung, tranche.amount, plan.is_reserve)
            if tranche.amount < prefs.min_rung:
                types = frozenset({CALL_MONEY})
            source = f"{plan.key}-r{rung_no[plan.key]}"
            chosen = planner.park(tranche.date, plan.due, tranche.amount, source) if parent.parked_after else None
            if chosen is not None:
                ranked, be, bn, considered = [chosen], None, None, 1
            else:  # re-investment, or the parking account can't take it (cap, insurance limit)
                chosen, ranked, be, bn, considered = planner.choose(plan.goal, tranche.date, plan.due, tranche.amount,
                                                                    source, types)
            # The parent's parking estimate is replaced by the re-investment's real value.
            covered[plan.key] -= pending.pop(parent.key, 0.0)
            rung = commit(plan, tranche, chosen, ranked, be, bn, considered, source, plan.due, types)
            parent.reinvested_into = rung.key
            continue
        left = tranche.amount
        order = sorted((p for p in plans if remaining(p) > 0.005
                        and (p.goal.earliest_date is None or p.due >= tranche.date)),
                       key=lambda p: (p.due, p.goal.priority, p.key))
        for plan in order:
            if left <= 0.005:
                break
            if not tranche.certain and plan.goal.priority <= 1:
                continue  # uncertain income never funds essential goals or planned payments
            limit = left - deficit(tranche.date, plan.goal.priority, tranche.certain)
            if limit <= 0.005:
                continue
            for _ in range(4):  # a goal may need several rungs (product maximum, insurance cap)
                need = remaining(plan)
                if need < MIN_ALLOCATION or limit < MIN_ALLOCATION:
                    break
                result = invest(plan, tranche, limit, need)
                chosen = result[0]
                if chosen.amount <= 0.005:
                    break
                commit(plan, tranche, *result)
                left -= chosen.amount
                limit -= chosen.amount
                if not plan.goal.earliest_date and remaining(plan) <= 0.005:
                    plan.full_by = tranche.date
        if left > 0.005:
            free.append((tranche.date, tranche.label, left))

    for plan in plans:
        plan.value = sum(r.end_value for r in plan.final_rungs) if plan.goal.earliest_date else \
            sum(r.amount for r in plan.rungs)
    return plans, planner, free


def _finish(plans, planner, free, market, prefs, profile, today, fast=False):
    report = tax.assess(planner.events, profile)
    for plan in plans:
        for rung in plan.rungs:
            rung.tax = report.tax_by_source.get(rung.key, 0.0)
        plan.tax = sum(r.tax for r in plan.rungs)
        plan.shortfall = max(0.0, float(plan.goal.amount) - plan.after_tax) if not plan.is_reserve else \
            max(0.0, float(plan.goal.amount) - plan.value)
    if fast:
        return report
    for plan in plans:
        for rung in plan.rungs:
            rung.badges = _badges(rung, plan.goal, SCENARIO if planner.curve.scenario else planner.curve.mode)
            if rung.held:
                continue  # already bought: no price risk model or broker comparison from its stored terms
            rung.risk = _risk(planner, rung, plan.goal, plan.due)
            if rung.quote and rung.quote.is_security:
                rung.broker_costs = _broker_costs(planner, rung, plan)
        # Floating-rate risk: money in call money (rungs and parked payouts) earns 1 pp less.
        exposure = 0.0
        for r in plan.final_rungs if plan.goal.earliest_date else []:
            if r.quote and r.quote.type == CALL_MONEY:
                exposure += r.amount * val.years(r.start, plan.due)
            elif r.maturity:
                exposure += r.option.valuation.value_at_maturity * val.years(r.maturity, plan.due)
        plan.floating_risk = -exposure * 0.01
        # Firm fixed-rate rungs; a parked payout counts with its parking rung's value on the goal date.
        by_key = {r.key: r for r in plan.rungs}
        plan.locked = sum(by_key[r.reinvested_into].end_value if r.parked_after else r.end_value
                          for r in plan.rungs if r.firm and r.quote and r.quote.type != CALL_MONEY
                          and (r.reinvested_into is None or r.parked_after))
        if plan.is_reserve:
            plan.guaranteed = plan.value
            plan.expected = sum(
                planner.value(r.quote, r.amount, r.start, r.end, r.option.broker, "exp", True).end_value
                if r.quote and not r.held else r.end_value if r.held else r.amount for r in plan.final_rungs)
    return report


def _broker_costs(planner, rung, plan):
    q, o = rung.quote, rung.option
    out = []
    for b in planner.market.brokers:
        if q.type == BUND and o.amount < b.min_bond_order:
            out.append((b.name, None, None, b.name in planner.existing,
                        T("minimum order €%(amount)s", amount=f"{b.min_bond_order:,.0f}")))
            continue
        v = planner.value(q, o.amount, o.start, rung.end, b, "cmp", True)
        out.append((b.name, val.order_fee(b, o.amount), v.end_value, b.name in planner.existing, ""))
    return sorted(out, key=lambda x: (x[2] is None, -(x[2] or 0)))


def _ledger(plans, budget, cashflows, report, events, today, extra_monthly=0.0):
    """Current account: money in (capital, savings, income, released rungs), money out (purchases,
    goal and planned payments, January Vorabpauschale tax). Invariant: balance ≥ 0 (plan §1.7)."""
    entries = []
    if float(budget.starting_capital):
        entries.append((today, T("Money available now"), float(budget.starting_capital)))
    last = max([p.due for p in plans] + [today + timedelta(days=UNDATED_HORIZON_DAYS)])
    for d in saving_dates(today, last, getattr(budget, "savings_anchor", None)):
        entries.append((d, T("Monthly savings"), float(budget.monthly_savings) + extra_monthly))
    for c in cashflows:
        if c.amount > 0:
            entries.append((max(c.date, today), T("Income: %(label)s", label=c.label), float(c.amount)))
        else:
            entries.append((c.date, T("Payment: %(label)s", label=c.label), float(c.amount)))
    vap_share, vap_events = _vap_taxes(events, report)
    for plan in plans:
        for r in plan.rungs:
            if r.tranche.kind not in ("reinvest", "held") and r.quote is not None:
                entries.append((r.start, T("Invest: %(label)s", label=r.option.label), -r.amount))
        if not plan.goal.earliest_date:
            continue  # the buffer stays invested
        released = sum(r.end_value - (r.tax - vap_share.get(r.key, 0.0)) for r in plan.final_rungs)
        entries.append((plan.due, T("Back from investments for “%(goal)s”", goal=plan.goal.name), released))
        if not plan.is_reserve:
            entries.append((plan.due, T("Goal: %(goal)s", goal=plan.goal.name), -min(float(plan.goal.amount), released)))
    for (d, inst, amount), tax_due in vap_events:
        if tax_due > 0.005:
            entries.append((d, T("Vorabpauschale tax at %(institution)s", institution=inst), -tax_due))
    entries.sort(key=lambda e: (e[0], -e[2]))
    balance, ledger, ok = 0.0, [], True
    for d, label, amount in entries:
        balance += amount
        ledger.append((d, label, amount, balance))
        if balance < -0.5:
            ok = False
    return ledger, ok


def _vap_taxes(events, report):
    """Tax on Vorabpauschalen, attributed like tax.assess does (pro rata to positive income per year).
    Returns ({source: tax}, [((date, institution, amount), tax)])."""
    positive = defaultdict(float)
    for e in events:
        if e.amount > 0:
            positive[e.date.year] += e.amount
    tax_by_year = {y.year: y.tax for y in report.years}
    by_source, per_event = defaultdict(float), []
    for e in events:
        if e.kind == "vorabpauschale" and e.amount > 0:
            t = tax_by_year.get(e.date.year, 0.0) * e.amount / positive[e.date.year] if positive[e.date.year] else 0.0
            by_source[e.source] += t
            per_event.append(((e.date, e.institution, e.amount), t))
    return dict(by_source), per_event


def _calendar_source(tranche, parent):
    """Where the money of an investment comes from, for the cash-flow calendar."""
    if tranche.kind == "capital":
        return T("Money available now")
    if tranche.kind == "savings":
        return tranche.label  # "Monthly savings Nov 2026 – Jan 2027"
    if tranche.kind == "income":
        if tranche.certain:
            return T("One-time payment: %(label)s", label=tranche.label)
        return T("One-time payment: %(label)s (uncertain)", label=tranche.label)
    if parent is not None:
        return T("Payout of %(label)s", label=parent.option.label)
    return T("Payout of an earlier investment")


def _calendar(plans, report, events, today):
    items = []
    for p in plans:
        by_key = {r.key: r for r in p.rungs}
        for r in p.rungs:
            if r.quote is None:
                continue
            if r.held:  # bought earlier: only its payout is ahead
                for d, label, amount in r.option.valuation.payments:
                    items.append(CalendarItem(d, T("%(payment)s (%(goal)s)", payment=label, goal=p.goal.name), amount,
                                              "payout", T("From %(label)s", label=r.option.label)))
                continue
            parent = by_key.get(r.tranche.parent)
            if r.tranche.kind != "reinvest":
                text = T("Invest for “%(goal)s”: %(label)s", goal=p.goal.name, label=r.option.label)
            elif parent and parent.parked_after:
                text = T("Park in call money for “%(goal)s”: %(label)s", goal=p.goal.name, label=r.option.label)
            else:
                text = T("Re-invest for “%(goal)s”: %(label)s", goal=p.goal.name, label=r.option.label)
            items.append(CalendarItem(r.start, text if r.firm else T("%(item)s (planned)", item=text), r.amount, "buy",
                                      _calendar_source(r.tranche, parent)))
            for d, label, amount in r.option.valuation.payments:
                items.append(CalendarItem(d, T("%(payment)s (%(goal)s)", payment=label, goal=p.goal.name), amount,
                                          "payout", T("From %(label)s", label=r.option.label)))
        if p.goal.earliest_date:
            if p.is_reserve:
                items.append(CalendarItem(p.goal.earliest_date, T("Pay: %(goal)s", goal=p.goal.name),
                                          float(p.goal.amount), "payment", T("Planned payment (one-time)")))
            else:
                items.append(CalendarItem(p.goal.earliest_date, T("Goal: %(goal)s", goal=p.goal.name),
                                          float(p.goal.amount), "goal", T("Your goal")))
    for (d, inst, amount), tax_due in _vap_taxes(events, report)[1]:
        items.append(CalendarItem(d, T("Vorabpauschale at %(institution)s: keep cash in the clearing account",
                                       institution=inst), amount, "tax", T("Tax on fund holdings")))
    for y in sorted({y.year for y in report.years if y.year > today.year}):
        items.append(CalendarItem(date(y, 1, 1), T("Check your exemption orders (Freistellungsaufträge) for %(year)s",
                                                   year=str(y)), None, "tax", T("Yearly reminder")))
    # Sorted by the English text, so the order is the same in every language.
    return sorted(items, key=lambda i: (i.date, i.kind, english(i.label)))


def used_accounts(plans, prefs):
    """New accounts the plan actually uses (not the user's own, not the current account, not where they hold)."""
    held = {r.option.account for p in plans for r in p.rungs if r.held}
    return sorted({r.option.account for p in plans for r in p.rungs if r.quote is not None and not r.held}
                  - set(prefs.my_brokers) - held - {CURRENT_ACCOUNT})


ACCOUNT_PASSES = 3
MAX_CANDIDATE_ACCOUNTS = 4  # at most 2^4 = 16 account sets are compared


def plan_net(plans, free):
    """One figure per plan: surplus (+) or shortfall (−) after tax on the goal dates, interest of undated goals,
    missing guaranteed money for planned payments, plus money not needed for goals."""
    total = sum(a for _, _, a in free)
    for p in plans:
        if p.is_reserve:
            total += min(0.0, p.value - float(p.goal.amount))
        elif p.goal.earliest_date:
            total += p.after_tax - float(p.goal.amount)
        else:
            total += p.interest_after_tax
    return total


def plan_accounts(goals, budget, cashflows, market, prefs, profile, today, holdings=()):
    """Which new accounts the plan opens, decided for the whole plan.

    Greedy passes decide goal by goal, so the first goal that opens an account wins: another account that would serve
    the later goals better then fails the new-account hurdle. Instead: collect the accounts the greedy passes use
    (re-run with them as existing until stable) and the strongest accounts the hurdle turned down, then compare every
    subset of them with only those accounts allowed,
    scored by plan_net minus the hurdle per new account used. Ties: fewer accounts. Returns the chosen set (sorted)."""
    accounts, candidates, rejected = (), set(), defaultdict(float)
    for _ in range(ACCOUNT_PASSES):
        plans, planner, _free = _simulate(goals, budget, cashflows, market, prefs, profile, today, {}, fast=True,
                                          holdings=holdings, accounts=accounts)
        found = tuple(used_accounts(plans, prefs))
        candidates |= set(found)
        for a, gain in planner.rejected.items():
            rejected[a] = max(rejected[a], gain)
        if found == accounts:
            break
        accounts = found
    # Accounts the hurdle turned down, by how much they would have added in total (strongest first).
    others = [a for a, _g in sorted(rejected.items(), key=lambda x: (-x[1], x[0])) if a not in candidates]
    candidates = sorted(candidates)[:MAX_CANDIDATE_ACCOUNTS]
    candidates += others[:max(0, MAX_CANDIDATE_ACCOUNTS - len(candidates))]
    if not candidates:
        return ()
    cap = None if prefs.max_accounts is None else prefs.max_accounts - len(set(prefs.my_brokers))
    best = None
    for mask in range(1 << len(candidates)):
        subset = tuple(a for i, a in enumerate(candidates) if mask >> i & 1)
        if cap is not None and len(subset) > cap:
            continue
        plans, planner, free = _simulate(goals, budget, cashflows, market, prefs, profile, today, {}, fast=True,
                                         holdings=holdings, accounts=subset, closed=True)
        _finish(plans, planner, free, market, prefs, profile, today, fast=True)
        used = tuple(used_accounts(plans, prefs))
        score = plan_net(plans, free) - prefs.hurdle * len(used)
        key = (round(score, 2), -len(used), used)
        if best is None or key > best[0]:
            best = (key, used)
    return best[1]


def build_ladder(goals, budget, cashflows, market, prefs, profile, today, holdings=()):
    targets = {}
    accounts = plan_accounts(goals, budget, cashflows, market, prefs, profile, today, holdings)
    # Size after tax: add each goal's attributed tax to its target and re-run (plan §1.5).
    for _ in range(TAX_ITERATIONS):
        plans, planner, free = _simulate(goals, budget, cashflows, market, prefs, profile, today, targets, fast=True,
                                         holdings=holdings, accounts=accounts, closed=True)
        report = _finish(plans, planner, free, market, prefs, profile, today, fast=True)
        new_targets = {p.key: p.tax for p in plans if not p.is_reserve}
        if all(abs(new_targets.get(k, 0) - targets.get(k, 0)) < 1.0 for k in new_targets):
            targets = new_targets
            break
        targets = new_targets
    plans, planner, free = _simulate(goals, budget, cashflows, market, prefs, profile, today, targets, holdings=holdings,
                                     accounts=accounts, closed=True)
    report = _finish(plans, planner, free, market, prefs, profile, today)

    goal_plans = [p for p in plans if not p.is_reserve]
    reserve_plans = [p for p in plans if p.is_reserve]

    # Extra monthly saving: earmarked per goal (parked in call money) and for all goals (bisection).
    for p in goal_plans:
        if p.shortfall > 0.005 and p.goal.earliest_date:
            months = val.month_dates(today, max(0, months_of_saving(today, p.due) - 1))
            annuity = sum(planner.cash.growth(d, p.due) for d in months)
            p.monthly_needed = p.shortfall / annuity if annuity else p.shortfall
    monthly_all = 0.0
    if any(not p.on_track for p in goal_plans if p.goal.earliest_date):
        lo, hi = 0.0, max(p.monthly_needed for p in goal_plans) * len(goal_plans) + 1
        for _ in range(8):
            mid = (lo + hi) / 2
            sim, sim_planner, sim_free = _simulate(goals, budget, cashflows, market, prefs, profile, today, targets,
                                                   extra_monthly=mid, fast=True, holdings=holdings, accounts=accounts,
                                                   closed=True)
            _finish(sim, sim_planner, sim_free, market, prefs, profile, today, fast=True)
            if all(p.on_track for p in sim if not p.is_reserve and p.goal.earliest_date):
                hi = mid
            else:
                lo = mid
        monthly_all = hi

    ledger, ledger_ok = _ledger(plans, budget, cashflows, report, planner.events, today)
    warnings = []
    if not ledger_ok:
        warnings.append(T("Your current account would go below zero at some point; see the cash-flow ledger."))
    for p in reserve_plans:
        if not p.on_track:
            warnings.append(T("The planned payment “%(name)s” on %(date)s isn't fully guaranteed: €%(amount)s missing.",
                              name=p.goal.name, date=f"{p.goal.earliest_date:%d %b %Y}", amount=f"{p.shortfall:,.0f}"))
    rungs = [r for p in plans for r in p.rungs]
    if any((r.option.broker and not r.option.broker.verified) or (r.quote and r.quote.sample) for r in rungs):
        warnings.append(T("Broker conditions (fees, interest on cash) are sample values from comparison sites, not "
                          "verified against the price lists."))
    return Ladder(
        goals=goal_plans, reserves=reserve_plans,
        accounts_existing=sorted(prefs.my_brokers), accounts_new=used_accounts(plans, prefs),
        tax=report, calendar=_calendar(plans, report, planner.events, today), ledger=ledger, ledger_ok=ledger_ok,
        warnings=warnings, as_of=market.as_of, free=free, monthly_needed_all=monthly_all,
        considered=planner.considered, rate_assumption=prefs.rate_assumption, curve_custom=bool(prefs.custom_curve),
        scenario=planner.curve.scenario,
    )
