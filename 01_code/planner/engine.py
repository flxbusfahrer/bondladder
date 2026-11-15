"""Goal-to-ladder engine. Pure Python, no Django imports: easy to unit-test and backtest.

Design rules:
- Ad-blind: the only rate input is the staff-curated snapshot in 03_input/.
  The engine never reads ads.Offer or anything an advertiser entered.
- Amounts are nominal EUR (no inflation adjustment), as Decimal.
- Two separate constraints per goal:
  1. date window: every rung must mature on or before `earliest_date`;
  2. liquidity: restricts only which instrument types are allowed.
- Funding order: priority first (essential before important before nice-to-have),
  then liquid goals without a date, then earliest date first. On a shortfall,
  higher-priority goals are funded fully before lower ones (no pro-rata cuts).
"""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

LIQUID, SEMI_LIQUID, LOCKED = "liquid", "semi_liquid", "locked"
CALL_MONEY, FIXED_DEPOSIT, BUND, TM_ETF, MM_ETF = "call_money", "fixed_deposit", "bund", "tm_etf", "mm_etf"

# "Liquid" = cash within about 3 business days with negligible price risk (money-market ETFs settle T+2).
# Fixed deposits typically can't be broken early in Germany, so only "locked" goals may use them.
ALLOWED_INSTRUMENTS = {
    LIQUID: frozenset({CALL_MONEY, MM_ETF}),
    SEMI_LIQUID: frozenset({CALL_MONEY, MM_ETF, BUND, TM_ETF}),
    LOCKED: frozenset({CALL_MONEY, MM_ETF, FIXED_DEPOSIT, BUND, TM_ETF}),
}

ZERO = Decimal("0")


@dataclass(frozen=True)
class Goal:
    name: str
    amount: Decimal
    earliest_date: date | None  # None only for liquid goals (e.g. an emergency buffer)
    target_date: date | None
    liquidity: str
    priority: int  # 1 = essential, 2 = important, 3 = nice-to-have
    id: int | None = None

    def needed_by(self, today: date) -> date:
        """Money must be available from the earliest date (or now, if undated)."""
        return self.earliest_date or today


@dataclass(frozen=True)
class Budget:
    monthly_savings: Decimal
    starting_capital: Decimal  # liquid today: the tracked cash balance (planner.tracking)
    savings_anchor: date | None = None  # monthly savings fall on this day of the month (None: one month from today)


@dataclass(frozen=True)
class Cashflow:
    date: date
    amount: Decimal  # signed: inflow > 0, outflow < 0
    label: str = ""
    certain: bool = True  # uncertain income never funds essential goals or planned payments
    id: int | None = None


@dataclass(frozen=True)
class GoalStatus:
    goal: Goal
    funded: Decimal
    shortfall: Decimal

    @property
    def on_track(self) -> bool:
        return self.shortfall == ZERO


@dataclass(frozen=True)
class Feasibility:
    statuses: list[GoalStatus]
    uncovered_payments: list[Cashflow]  # planned outflows the budget can't cover


def funding_order(goals: list[Goal]) -> list[Goal]:
    return sorted(goals, key=lambda g: (g.priority, g.earliest_date is not None, g.earliest_date or date.min, g.name))


def months_of_saving(today: date, until: date) -> int:
    """Number of monthly savings instalments between today and `until` (one per month boundary)."""
    return max(0, (until.year - today.year) * 12 + until.month - today.month)


def check_feasibility(goals: list[Goal], budget: Budget, cashflows: list[Cashflow], today: date) -> Feasibility:
    """Deliberately crude check: no interest, money must be there by each goal's earliest date.

    Greedy in funding order. A goal gets the largest amount that keeps the
    cumulative balance non-negative at every later checkpoint (goal dates and
    planned payment dates), so a later goal can't use money an earlier one needs.
    """

    def available(d: date) -> Decimal:
        inflows = sum((c.amount for c in cashflows if c.date <= d), ZERO)
        return budget.starting_capital + budget.monthly_savings * months_of_saving(today, d) + inflows

    allocations: list[tuple[date, Decimal]] = []

    def allocated_by(d: date) -> Decimal:
        return sum((a for when, a in allocations if when <= d), ZERO)

    checkpoints = sorted({g.needed_by(today) for g in goals} | {c.date for c in cashflows} | {today})
    statuses = []
    for goal in funding_order(goals):
        needed = goal.needed_by(today)
        room = min(available(c) - allocated_by(c) for c in checkpoints if c >= needed)
        funded = max(ZERO, min(goal.amount, room))
        allocations.append((needed, funded))
        statuses.append(GoalStatus(goal, funded, goal.amount - funded))

    uncovered = [c for c in cashflows if c.amount < ZERO and available(c.date) < ZERO]
    return Feasibility(statuses, uncovered)


def build_ladder(goals, budget, cashflows, market, prefs, profile, today, holdings=()):
    """The optimizer lives in planner/optimizer.py (imported lazily: it builds on this module)."""
    from planner import optimizer

    return optimizer.build_ladder(goals, budget, cashflows, market, prefs, profile, today, holdings)
