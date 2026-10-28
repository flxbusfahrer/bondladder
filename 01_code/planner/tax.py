"""German taxation of the ladder's capital income (plan §3b). Pure Python, no Django.

Simplifications (stated in the UI and the plan):
- Negative income (Bund accrued interest paid at purchase, losses) offsets positive income of the
  same year, as if the tax return or the same broker's loss pot settles it.
- The Basiszins for the Vorabpauschale is assumed to stay at the 2026 value in later years.
- The personal-rate mode takes the user's estimate; no progressive-tax calculation.
Not tax advice.
"""
import math
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date

FLAT_TAX = 0.25
SOLI = 0.055
BASISZINS = {2026: 0.032}  # BMF letter of 13 Jan 2026 (§18 InvStG); later years: assumed equal
BASISZINS_DEFAULT = 0.032
BASISERTRAG_FACTOR = 0.7
ALLOWANCE_SINGLE, ALLOWANCE_JOINT = 1000.0, 2000.0
FSA_ROUNDING = 10

STANDARD, NV_CERTIFICATE, PERSONAL_RATE = "standard", "nv_certificate", "personal_rate"


def flat_rate(church_pct=0):
    """Total flat-tax rate incl. Soli and church tax (§32d(1) EStG: tax = e / (4 + k))."""
    k = church_pct / 100
    income_tax = 1 / (4 + k)
    return income_tax * (1 + SOLI + k)


def basiszins(year):
    return BASISZINS.get(year, BASISZINS_DEFAULT)


@dataclass(frozen=True)
class TaxProfile:
    allowance: float = ALLOWANCE_SINGLE
    used_elsewhere: float = 0.0
    church_pct: int = 0
    mode: str = STANDARD
    personal_rate: float | None = None  # percent, only for PERSONAL_RATE
    files_return: bool = False

    @property
    def rate(self):
        if self.mode == NV_CERTIFICATE:
            return 0.0
        flat = flat_rate(self.church_pct)
        if self.mode == PERSONAL_RATE and self.personal_rate is not None:
            return min(self.personal_rate / 100, flat)  # Günstigerprüfung only applies if it is lower
        return flat

    @property
    def available_allowance(self):
        return max(0.0, self.allowance - self.used_elsewhere)


@dataclass(frozen=True)
class IncomeEvent:
    date: date
    amount: float  # signed EUR; negative = negative income (e.g. accrued interest paid)
    institution: str
    auto_tax: bool  # institution withholds German tax automatically (exemption order possible)
    source: str  # key of the rung or pot the income belongs to (for attributing tax to goals)
    kind: str  # interest, coupon, accrued_paid, gain, vorabpauschale, distribution
    firm: bool = True


@dataclass
class YearTax:
    year: int
    income: float = 0.0
    allowance: float = 0.0
    allowance_used: float = 0.0
    taxable: float = 0.0
    tax: float = 0.0
    by_institution: dict = field(default_factory=dict)  # institution -> income

    @property
    def allowance_left(self):
        return max(0.0, self.allowance - self.allowance_used)

    @property
    def used_pct(self):
        return 100.0 if not self.allowance else min(100.0, 100 * self.allowance_used / self.allowance)


@dataclass(frozen=True)
class FsaLine:
    institution: str
    expected_income: float
    suggested: float


@dataclass
class TaxReport:
    profile: TaxProfile
    years: list  # [YearTax]
    tax_by_source: dict  # source -> tax attributed
    fsa: dict  # year -> [FsaLine]
    tax_return_items: dict  # year -> {institution: income} at banks without automatic deduction
    vorabpauschale: list  # [(date, institution, amount)]

    @property
    def total_tax(self):
        return sum(y.tax for y in self.years)

    @property
    def total_income(self):
        return sum(y.income for y in self.years)

    @property
    def needs_tax_return(self):
        return any(self.tax_return_items.values())


def tax_for_years(income_by_year, profile):
    """Tax per year for a {year: income} mapping."""
    allowance = profile.available_allowance
    return {y: max(0.0, inc - allowance) * profile.rate for y, inc in income_by_year.items()}


def total_tax(events, profile):
    by_year = defaultdict(float)
    for e in events:
        by_year[e.date.year] += e.amount
    return sum(tax_for_years(by_year, profile).values())


def incremental_tax(existing, extra, profile):
    """Extra tax that `extra` events cause on top of `existing` (used to break near-ties)."""
    return total_tax(list(existing) + list(extra), profile) - total_tax(existing, profile)


def incremental_by_year(income_by_year, extra_events, profile):
    """Fast version of incremental_tax for a committed {year: income} mapping."""
    if not extra_events or profile.rate == 0:
        return 0.0
    extra = defaultdict(float)
    for e in extra_events:
        extra[e.date.year] += e.amount
    allowance = profile.available_allowance
    out = 0.0
    for y, amount in extra.items():
        base = income_by_year.get(y, 0.0)
        out += (max(0.0, base + amount - allowance) - max(0.0, base - allowance)) * profile.rate
    return out


def ceil_to(value, step=FSA_ROUNDING):
    return math.ceil(value / step) * step if value > 0 else 0.0


def fsa_split(year_events, allowance):
    """Exemption-order split for one year: firm income first, then the largest income first."""
    income = defaultdict(float)
    firm = defaultdict(bool)
    for e in year_events:
        if e.auto_tax:
            income[e.institution] += e.amount
            firm[e.institution] |= e.firm
    lines, left = [], allowance
    for inst in sorted(income, key=lambda i: (not firm[i], -income[i], i)):
        want = ceil_to(income[inst])
        give = min(want, left)
        left -= give
        lines.append(FsaLine(inst, round(income[inst], 2), give))
    return lines


def assess(events, profile):
    events = sorted(events, key=lambda e: (e.date, e.source))
    by_year = defaultdict(list)
    for e in events:
        by_year[e.date.year].append(e)

    years, tax_by_source, fsa, kap = [], defaultdict(float), {}, {}
    allowance = profile.available_allowance
    for year in sorted(by_year):
        items = by_year[year]
        yt = YearTax(year=year, allowance=allowance)
        for e in items:
            yt.income += e.amount
            yt.by_institution[e.institution] = yt.by_institution.get(e.institution, 0.0) + e.amount
        yt.allowance_used = min(allowance, max(0.0, yt.income))
        yt.taxable = max(0.0, yt.income - allowance)
        yt.tax = yt.taxable * profile.rate
        # Attribute the year's tax to sources in proportion to their positive income.
        positive = defaultdict(float)
        for e in items:
            if e.amount > 0:
                positive[e.source] += e.amount
        total_positive = sum(positive.values())
        if yt.tax and total_positive:
            for source, amount in positive.items():
                tax_by_source[source] += yt.tax * amount / total_positive
        fsa[year] = fsa_split(items, allowance)
        manual = defaultdict(float)
        for e in items:
            if not e.auto_tax:
                manual[e.institution] += e.amount
        kap[year] = {k: round(v, 2) for k, v in manual.items() if abs(v) >= 0.01}
        years.append(yt)

    vap = [(e.date, e.institution, e.amount) for e in events if e.kind == "vorabpauschale" and e.amount > 0]
    return TaxReport(profile, years, dict(tax_by_source), fsa, kap, vap)


# --- Fund taxation helpers (Vorabpauschale, §18 InvStG) -------------------------------------------

def vorabpauschale(year, value_start, value_end, distributions=0.0, months_before_purchase=0):
    """Advance lump sum for one calendar year.

    Basisertrag = value at the start of the year × Basiszins × 0.7, minus distributions,
    capped at the actual increase in value plus distributions; reduced by 1/12 for each
    full month before purchase in the purchase year. Counts as received on the first
    working day of the next year.
    """
    basis = value_start * basiszins(year) * BASISERTRAG_FACTOR
    cap = max(0.0, value_end - value_start + distributions)
    amount = max(0.0, min(basis, cap) - distributions)
    return amount * (12 - months_before_purchase) / 12
