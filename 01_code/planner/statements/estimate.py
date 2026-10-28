"""Free-cash-flow estimate from categorised transactions. Pure Python, no Django.

Method (agreed with the security/engineering review):
- only full calendar months; the first/last month count as full if the data
  starts by the 5th / ends in the last 5 days of the month;
- salary booked shortly before month end is shifted to the following month
  (usual salary day detected from the data, fallback: the 25th);
- one-offs flagged by the user and own-account transfers are ignored;
- existing savings transfers count as spending only if the user says they continue;
- median over months plus the range; the suggested savings amount is
  conservative (lower quartile, rounded down to €10, never below 0).
"""
import calendar
import statistics
from dataclasses import dataclass, field
from datetime import date
from decimal import ROUND_FLOOR, Decimal

from planner.statements.categorize import FIXED, INCOME, SAVINGS, TRANSFER, VARIABLE, group_of

MIN_MONTHS = 3
FALLBACK_SALARY_DAY = 25
ZERO = Decimal("0")


@dataclass(frozen=True)
class Tx:
    date: date
    amount: Decimal
    category: str
    one_off: bool = False


@dataclass
class MonthRow:
    month: date  # first day of the month
    income: Decimal = ZERO
    fixed: Decimal = ZERO
    variable: Decimal = ZERO
    savings: Decimal = ZERO
    by_category: dict = field(default_factory=dict)

    @property
    def fcf(self) -> Decimal:
        return self.income + self.fixed + self.variable + self.savings


@dataclass
class Estimate:
    months: list[MonthRow]
    enough_data: bool
    salary_day: int | None
    median: Decimal | None = None
    low: Decimal | None = None
    high: Decimal | None = None
    suggested: Decimal | None = None
    savings_seen: Decimal = ZERO  # average monthly savings transfers found in the data


def _month(d: date) -> date:
    return d.replace(day=1)


def _next_month(d: date) -> date:
    return date(d.year + d.month // 12, d.month % 12 + 1, 1)


def usual_salary_day(transactions: list[Tx]) -> int | None:
    """Median booking day of the main income (payments of at least half the largest one)."""
    salaries = [t for t in transactions if t.category == "salary" and t.amount > 0 and not t.one_off]
    if not salaries:
        return None
    largest = max(t.amount for t in salaries)
    days = [t.date.day for t in salaries if t.amount >= largest / 2]
    return int(statistics.median(days)) if len(days) >= 2 else None


def _previous_month(d: date) -> date:
    return date(d.year - 1, 12, 1) if d.month == 1 else date(d.year, d.month - 1, 1)


def full_months(start: date, end: date) -> list[date]:
    first = _month(start) if start.day <= 5 else _next_month(start)
    last_day = calendar.monthrange(end.year, end.month)[1]
    last = _month(end) if end.day > last_day - 5 else _previous_month(end)
    months, current = [], first
    while current <= last:
        months.append(current)
        current = _next_month(current)
    return months


def booking_month(t: Tx, salary_day: int | None) -> date:
    """Salary paid at the end of a month is meant for the next one."""
    if t.category == "salary" and t.amount > 0:
        if salary_day is None:
            shift = t.date.day >= FALLBACK_SALARY_DAY
        else:
            shift = salary_day >= 15 and t.date.day >= salary_day - 3  # a few days early around weekends
        if shift:
            return _next_month(t.date)
    return _month(t.date)


def _round_down_10(value: Decimal) -> Decimal:
    return (value / 10).to_integral_value(rounding=ROUND_FLOOR) * 10


def estimate(transactions: list[Tx], savings_continue: bool) -> Estimate:
    if not transactions:
        return Estimate([], False, None)
    salary_day = usual_salary_day(transactions)
    months = {m: MonthRow(m) for m in full_months(min(t.date for t in transactions), max(t.date for t in transactions))}
    # If salaries are shifted, months before the first shifted salary lack their income: drop them.
    shifted = [
        booking_month(t, salary_day) for t in transactions
        if t.category == "salary" and t.amount > 0 and booking_month(t, salary_day) != _month(t.date)
    ]
    if shifted:
        months = {m: row for m, row in months.items() if m >= min(shifted)}
    savings_total = ZERO
    for t in transactions:
        if t.one_off:
            continue
        row = months.get(booking_month(t, salary_day))
        if row is None:
            continue
        group = group_of(t.category)
        if group == TRANSFER:
            continue
        row.by_category[t.category] = row.by_category.get(t.category, ZERO) + t.amount
        if group == INCOME:
            row.income += t.amount
        elif group == FIXED:
            row.fixed += t.amount
        elif group == VARIABLE:
            row.variable += t.amount
        elif group == SAVINGS:
            savings_total += t.amount
            if savings_continue:
                row.savings += t.amount

    rows = sorted(months.values(), key=lambda r: r.month)
    result = Estimate(rows, len(rows) >= MIN_MONTHS, salary_day)
    if rows:
        result.savings_seen = -savings_total / len(rows)
    if result.enough_data:
        values = [r.fcf for r in rows]
        result.median = Decimal(statistics.median(values)).quantize(Decimal("0.01"))
        result.low, result.high = min(values), max(values)
        lower_quartile = Decimal(statistics.quantiles(values, n=4, method="inclusive")[0])
        result.suggested = max(ZERO, _round_down_10(min(result.median, lower_quartile)))
    return result
