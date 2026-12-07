"""Value of one product position at a horizon date, after fees and before tax (plan §3; v2 with Marius).

Pure Python. Money math uses floats internally (fractional compounding); the engine rounds to cents
at its boundary. Yields are percent p.a.

Rates that apply after today follow the user's rate assumption (planner.curves.RateModel, plan §5):
- "constant" (default, "if today's rates stay unchanged – not a forecast"): call money keeps its rate;
  deposits keep today's rate for their term; a Bund or ETF bought later is priced at today's yield
  shifted along the curve: y(s) = y(today) + z(M − s) − z(M − today) (roll-down);
- "forward": rates implied by today's curve. Deposits: today's rate + [f(s, s+T) − z(T)]; floating
  rates: + [f(t, t+1m) − z(1m)]; Bunds: no-arbitrage carry forward of today's price; ETFs: the shift at
  the bonds' average maturity. Every product keeps its spread over the official curve.
Guarantee mode (planned payments): floating interest counts at 0 %, ETFs are excluded.

Every valuation also returns the taxable income events (planner.tax.IncomeEvent) of the position.

Assumptions (shown in "How we rank"):
- Payouts before the horizon are parked in call money (the context's `cash`) until the horizon.
- Bunds settle T+2 (accrued interest, ACT/ACT ICMA); ETF liquidations pay out on the maturity date.
- Half-spreads: Bunds and target-maturity ETFs 0.10 %, money-market ETFs 0.02 %.
- Deposit rates are read as nominal p.a. with ACT/365 unless the data says otherwise.
- Target-maturity ETFs earn YTM − TER until the weighted average maturity (WAM) of their bonds and
  money-market rates (€STR − TER) afterwards. Without a published WAM, WAM ≈ duration × (1 + y),
  which is the Macaulay duration and at most the true WAM (conservative: more time in cash).
"""
import calendar
import math
from dataclasses import dataclass, field
from datetime import date, timedelta

from core.texts import T
from planner import curves, tax

HALF_SPREAD = {"bund": 0.0010, "tm_etf": 0.0010, "mm_etf": 0.0002}
SETTLEMENT_DAYS = 2


def add_months(d, months):
    month = d.month - 1 + months
    year = d.year + month // 12
    month = month % 12 + 1
    return date(year, month, min(d.day, calendar.monthrange(year, month)[1]))


def add_business_days(d, n):
    step = 1 if n >= 0 else -1
    while n:
        d += timedelta(days=step)
        if d.weekday() < 5:
            n -= step
    return d


def years(start, end):
    return max(0, (end - start).days) / 365


def effective(rate_pct, payouts_per_year=1):
    r = rate_pct / 100
    n = max(1, payouts_per_year)
    return (1 + r / n) ** n - 1


def Curve(par_points):
    """Constant official curve without a rate assumption (kept for single valuations and tests)."""
    return curves.legacy(par_points)


FLAT = curves.RateModel()


@dataclass(frozen=True)
class Cash:
    """Where idle money waits until the horizon (a call-money account, or 0 % in guarantee mode)."""

    rate_eff: float
    institution: str
    auto_tax: bool
    rates: "curves.RateModel | None" = None  # floating path (rate assumption); None = constant rate
    # Call-money offers: the offer rate holds until `step_date` (its rate guarantee), then `rate_after_eff`
    # (the typical market rate). None = the rate holds throughout.
    step_date: date | None = None
    rate_after_eff: float | None = None
    bonus_pa: float | None = None  # nominal bonus rate that holds until step_date (None = no bonus counted)

    def _growth(self, rate_eff, start, end):
        if end <= start:
            return 1.0
        if self.rates is None or not self.rates.active:
            return (1 + rate_eff) ** years(start, end)
        return self.rates.growth(math.log(1 + rate_eff), start, end, floor=True)

    def growth(self, start, end):
        if self.step_date is None or self.rate_after_eff is None or end <= self.step_date:
            return self._growth(self.rate_eff, start, end)
        if start >= self.step_date:
            return self._growth(self.rate_after_eff, start, end)
        return self._growth(self.rate_eff, start, self.step_date) * self._growth(self.rate_after_eff, self.step_date, end)

    def accrue(self, amount, start, end, source, firm=True):
        """Grow `amount` from start to end; one income event per calendar year (credited at year end)."""
        events, value, cursor = [], amount, start
        while cursor < end and amount > 0 and self.rate_eff:
            year_end = min(end, date(cursor.year, 12, 31))
            if year_end <= cursor:
                year_end = min(end, date(cursor.year + 1, 12, 31))
            new_value = value * self.growth(cursor, year_end)
            if new_value - value > 0.0049:
                events.append(tax.IncomeEvent(year_end, new_value - value, self.institution, self.auto_tax,
                                              source, "interest", firm))
            value, cursor = new_value, year_end
        return value, events


@dataclass(frozen=True)
class Context:
    today: date
    cash: Cash
    curve: curves.RateModel = FLAT  # the rate assumption (official + user curve, mode)
    estr: float = 0.0
    guarantee: bool = False  # floating interest at 0 % (planned payments)
    call_money_market: float | None = None  # typical call-money rate (% p.a., median of the offers); None = no fade

    @property
    def parking(self):
        return Cash(0.0, self.cash.institution, self.cash.auto_tax) if self.guarantee else self.cash


@dataclass
class Valuation:
    end_value: float
    invested: float
    fees: float
    maturity: date | None
    value_at_maturity: float
    events: list = field(default_factory=list)
    payments: list = field(default_factory=list)  # (date, label, amount) for the calendar
    yield_used: float | None = None  # yield actually used (after a static-curve shift)
    notes: list = field(default_factory=list)
    bonus_until: date | None = None  # call money: a bonus rate is counted until this date

    def rate_pa(self, start, end):
        t = years(start, end)
        if t <= 0 or self.invested <= 0:
            return 0.0
        return (self.end_value / self.invested) ** (1 / t) - 1


def order_fee(broker, amount):
    if broker is None:
        return 0.0
    if broker.free_from is not None and amount >= broker.free_from:
        return 0.0
    fee = broker.fee_fixed + broker.fee_pct / 100 * amount
    if broker.fee_min is not None:
        fee = max(fee, broker.fee_min)
    if broker.fee_max is not None:
        fee = min(fee, broker.fee_max)
    return fee


def _to_horizon(ctx, amount, when, end, source, firm, valuation):
    """Park a payout in call money until the horizon."""
    value, events = ctx.parking.accrue(amount, when, end, source, firm) if when < end else (amount, [])
    valuation.events += events
    return value


DEFAULT_RATE_GUARANTEE_MONTHS = 6


def bonus_end(quote, ctx):
    """When a call-money offer's bonus rate ends: the date in the data, else its months counted from the planning
    date (the account is opened now, not when a later rung starts). None = no bonus above the base rate."""
    if not quote.promo_yield_pa or quote.promo_yield_pa <= quote.yield_pa:
        return None
    if quote.promo_until:
        return quote.promo_until
    return add_months(ctx.today, quote.promo_months) if quote.promo_months else None


def call_money_cash(quote, start, ctx, guarantee_months=None, bonus=True):
    """The call-money account as a Cash, moving with €STR under the rate assumption.

    With a bonus rate that is still running at `start`: the bonus until it ends, then the base rate, but never more
    than the typical market rate (median of the call-money offers). Without: the base rate holds for
    DEFAULT_RATE_GUARANTEE_MONTHS, then the typical market rate if that is lower. `guarantee_months=0`: money moved
    into an account the user already has (no bonus, the typical rate from the start). `bonus=False`: the user
    already has this account and the bonus is for new customers only."""
    if ctx.guarantee:
        return Cash(0.0, quote.tax_institution, quote.tax_auto == "yes")
    rate, ppy, market = quote.yield_pa, quote.payouts_per_year, ctx.call_money_market
    tax_inst, auto = quote.tax_institution, quote.tax_auto == "yes"
    ends = bonus_end(quote, ctx) if bonus and guarantee_months is None else None
    if ends is not None and ends > start:
        after = min(rate, market) if market is not None else rate
        return Cash(effective(quote.promo_yield_pa, ppy), tax_inst, auto, ctx.curve, ends, effective(after, ppy),
                    quote.promo_yield_pa)
    step = after = None
    if market is not None and market < rate:
        step = add_months(start, guarantee_months if guarantee_months is not None else DEFAULT_RATE_GUARANTEE_MONTHS)
        after = effective(market, ppy)
    return Cash(effective(rate, ppy), tax_inst, auto, ctx.curve, step, after)


def call_money(quote, amount, start, end, ctx, source, firm=True, guarantee_months=None, bonus=True):
    rate = 0.0 if ctx.guarantee else quote.yield_pa
    own = call_money_cash(quote, start, ctx, guarantee_months, bonus)
    value, events = own.accrue(amount, start, end, source, firm)
    v = Valuation(value, amount, 0.0, None, value, events, yield_used=rate)
    market = ctx.call_money_market
    if own.bonus_pa is not None:
        v.bonus_until = own.step_date
        args = dict(bonus=f"{own.bonus_pa:.2f}", date=f"{own.step_date:%d %b %Y}", rate=f"{rate:.2f}",
                    market=f"{market:.2f}" if market is not None else "")
        if market is None or rate <= market:
            v.notes.append(T("Bonus rate %(bonus)s %% until %(date)s, then the base rate %(rate)s %% moving with €STR",
                             **args) if ctx.curve.active else
                           T("Bonus rate %(bonus)s %% until %(date)s, then the base rate %(rate)s %%", **args))
        else:
            v.notes.append(T("Bonus rate %(bonus)s %% until %(date)s, then the typical call-money rate (%(market)s %% "
                             "today) moving with €STR", **args) if ctx.curve.active else
                           T("Bonus rate %(bonus)s %% until %(date)s, then the typical call-money rate (%(market)s %% "
                             "today)", **args))
    elif own.step_date is not None and own.step_date < end:
        args = dict(rate=f"{rate:.2f}", date=f"{own.step_date:%d %b %Y}", market=f"{market:.2f}")
        v.notes.append(T("%(rate)s %% until %(date)s, then the typical call-money rate (%(market)s %% today) moving "
                         "with €STR", **args) if ctx.curve.active else
                       T("%(rate)s %% until %(date)s, then the typical call-money rate (%(market)s %% today)", **args))
    return v


def deposit_rate_at(quote, start, ctx):
    """Rate (% p.a.) of a deposit opened at `start`: today's rate, plus the curve change for its term if it
    is opened later (rate assumption). Retail deposit rates are floored at 0 %."""
    if start <= ctx.today or not quote.term_months:
        return quote.yield_pa
    return max(0.0, quote.yield_pa + ctx.curve.deposit_shift(start, quote.term_months / 12))


def _nominal_rate(quote, rate_pct=None):
    """Quoted deposit rate as a nominal rate p.a. (converts an effective quote)."""
    r = (quote.yield_pa if rate_pct is None else rate_pct) / 100
    n = max(1, quote.payouts_per_year)
    if quote.rate_basis == "effective":
        return n * ((1 + r) ** (1 / n) - 1)
    return r


def fixed_deposit(quote, amount, start, end, ctx, source, firm=True):
    """Terms under a year: simple interest at maturity. Longer terms: interest per payout period
    (n per year). Accumulating deposits compound; distributing ones pay out to call money."""
    maturity = add_months(start, quote.term_months)
    rate = deposit_rate_at(quote, start, ctx)
    v = Valuation(0.0, amount, 0.0, maturity, 0.0, yield_used=rate)
    auto = quote.tax_auto == "yes"
    inst = quote.tax_institution
    r = _nominal_rate(quote, rate)
    basis = 360 if quote.day_count == "ACT/360" else 365
    if quote.term_months < 12:
        interest = amount * r * (maturity - start).days / basis
        v.events.append(tax.IncomeEvent(maturity, interest, inst, auto, source, "interest", firm))
        at_maturity, payouts = amount + interest, 0.0
        principal = at_maturity
    else:
        n = max(1, quote.payouts_per_year)
        step = 12 // n if 12 % n == 0 else 12
        balance, payouts, cursor = amount, 0.0, start
        k = 1
        while True:
            credit_date = min(add_months(start, step * k), maturity)
            if quote.accumulating:
                interest = balance * ((1 + r / n) ** (n * years(cursor, credit_date)) - 1)
                balance += interest
            else:
                interest = amount * r * (credit_date - cursor).days / basis
                payouts += _to_horizon(ctx, interest, credit_date, end, source, firm, v)
            v.events.append(tax.IncomeEvent(credit_date, interest, inst, auto, source, "interest", firm))
            cursor = credit_date
            if credit_date >= maturity:
                break
            k += 1
        at_maturity = balance if quote.accumulating else balance + interest
        principal = balance
    v.value_at_maturity = at_maturity
    v.payments.append((maturity, T("Fixed deposit matures"), at_maturity))
    v.end_value = _to_horizon(ctx, principal, maturity, end, source, firm, v) + payouts
    return v


def coupon_dates(maturity, after, until):
    """Annual coupon dates (maturity anniversaries) in (after, until]."""
    dates, k = [], 0
    while True:
        d = add_months(maturity, -12 * k)
        if d <= after:
            break
        if d <= until:
            dates.append(d)
        k += 1
    return sorted(dates)


def last_coupon(maturity, on):
    k = 0
    while add_months(maturity, -12 * k) > on:
        k += 1
    return add_months(maturity, -12 * k)


def accrued_interest(coupon_pa, maturity, on):
    prev = last_coupon(maturity, on)
    nxt = add_months(prev, 12)
    return coupon_pa * (on - prev).days / max(1, (nxt - prev).days)


def clean_price_from_yield(coupon_pa, maturity, settle, yield_pct):
    """Clean price per 100 at a yield, ACT/ACT ICMA with annual coupons (Bundesbank convention)."""
    y = yield_pct / 100
    prev = last_coupon(maturity, settle)
    nxt = add_months(prev, 12)
    first = (nxt - settle).days / max(1, (nxt - prev).days)
    dates = coupon_dates(maturity, settle, maturity)
    dirty = sum(coupon_pa / (1 + y) ** (first + i) for i in range(len(dates)))
    dirty += 100 / (1 + y) ** (first + len(dates) - 1)
    return dirty - accrued_interest(coupon_pa, maturity, settle)


def bund_yield_at(quote, start, ctx):
    """Yield (% p.a.) for a purchase at `start`: today's quote, the roll-down along the curve ("constant"), or
    the no-arbitrage forward yield ("forward")."""
    if start <= ctx.today:
        return quote.yield_pa
    rates = ctx.curve
    if rates.mode == curves.FORWARD and rates.today is not None and quote.price:
        y = bund_forward_yield(quote, start, ctx) + rates.user_forward_premium(start, quote.maturity)
        return y + rates.overlay_pp(start, quote.maturity, y)  # the rate scenario on top (shift() has it built in)
    return quote.yield_pa + rates.shift(quote.maturity, ctx.today, start)


_FORWARD_CACHE = {}  # (official curve, bond, start, today) -> forward yield; shared by the optimizer's runs


def _bund_cashflows(quote, after):
    """[(date, amount per 100 nominal)] after `after`: annual coupons and the redemption."""
    flows = [(d, quote.coupon_pa) for d in coupon_dates(quote.maturity, after, quote.maturity)]
    if not flows:
        return [(quote.maturity, 100.0)]
    return flows[:-1] + [(quote.maturity, flows[-1][1] + 100.0)]


def _newton(f, x0, lo, hi, iterations=40):
    """Root of a smooth monotone f (numerical derivative), kept inside [lo, hi]."""
    x = x0
    for _ in range(iterations):
        fx = f(x)
        h = 1e-6
        d = (f(x + h) - fx) / h
        if d == 0:
            break
        step = fx / d
        x = min(hi, max(lo, x - step))
        if abs(step) < 1e-12:
            break
    return x


def bund_forward_yield(quote, start, ctx):
    """No-arbitrage forward yield of a Bund bought at `start` (cost of carry, e.g. Hull, Options, Futures and
    Other Derivatives): F = (B_dirty(t0) − PV of coupons until the forward settlement) / D(settlement), at the
    forward settlement date (T+2). Discount factors are the official curve plus the bond's own z-spread, so
    the bond keeps its spread; the forward clean price is converted back to a yield (ACT/ACT ICMA)."""
    official, t0 = ctx.curve.official, ctx.today
    key = (official.beta, quote.id, quote.price, quote.coupon_pa, quote.maturity, start, t0)
    if key in _FORWARD_CACHE:
        return _FORWARD_CACHE[key]
    settle0, settle = add_business_days(t0, SETTLEMENT_DAYS), add_business_days(start, SETTLEMENT_DAYS)
    if settle >= quote.maturity:
        return quote.yield_pa
    dirty0 = quote.price + accrued_interest(quote.coupon_pa, quote.maturity, settle0)
    a = curves.years_between(t0, settle0)
    za = official.zero(a)
    # (cash flow, years from today, official zero rate) once; the z-spread solve then only needs exp().
    flows = [(cf, b, official.zero(b)) for d, cf in _bund_cashflows(quote, settle0)
             for b in [curves.years_between(t0, d)]]

    def disc(b, zb, spread):  # discount factor from settle0 to b
        return math.exp(-(zb + spread) * b + (za + spread) * a)

    spread = _newton(lambda z: sum(cf * disc(b, zb, z) for cf, b, zb in flows) - dirty0, 0.0, -0.2, 0.2)
    bs = curves.years_between(t0, settle)
    carried = sum(cf * disc(b, zb, spread) for cf, b, zb in flows if b <= bs + 1e-12)
    forward_dirty = (dirty0 - carried) / disc(bs, official.zero(bs), spread)
    forward_clean = forward_dirty - accrued_interest(quote.coupon_pa, quote.maturity, settle)
    # Price as a function of the yield at the forward settlement (same convention as clean_price_from_yield).
    prev = last_coupon(quote.maturity, settle)
    first = (add_months(prev, 12) - settle).days / max(1, (add_months(prev, 12) - prev).days)
    n = len(coupon_dates(quote.maturity, settle, quote.maturity))
    accrued = accrued_interest(quote.coupon_pa, quote.maturity, settle)

    def clean(y_pct):
        y = y_pct / 100
        dirty = sum(quote.coupon_pa / (1 + y) ** (first + i) for i in range(n)) + 100 / (1 + y) ** (first + n - 1)
        return dirty - accrued

    result = _newton(lambda y: clean(y) - forward_clean, quote.yield_pa, -5.0, 25.0)
    if len(_FORWARD_CACHE) > 50000:
        _FORWARD_CACHE.clear()
    _FORWARD_CACHE[key] = result
    return result


def tm_etf_yield_at(quote, start, ctx):
    """Fund yield (% p.a.) for a purchase at `start`, shifted at the bonds' average maturity (WAM) rather than
    the fund's final date (portfolio approximation)."""
    if start <= ctx.today:
        return quote.yield_pa
    wam_date = ctx.today + timedelta(days=round(etf_wam(quote, ctx, ctx.today) * 365))
    anchor = wam_date if wam_date > start + timedelta(days=30) else quote.maturity
    return quote.yield_pa + ctx.curve.shift(anchor, ctx.today, start)


def bund(quote, amount, start, end, ctx, source, broker, custody_months=0, firm=True):
    """Buy at the clean price plus half-spread plus accrued interest (T+2); coupons and redemption
    go to call money. Tax: accrued interest paid = negative income in the purchase year; coupons when
    paid; the gain to par (after acquisition costs) at maturity. A later purchase is priced from
    today's yield shifted along the static curve."""
    hs = HALF_SPREAD["bund"]
    fee = order_fee(broker, amount) + custody_months * (broker.custody_month if broker else 0)
    settle = add_business_days(start, SETTLEMENT_DAYS)
    accrued = accrued_interest(quote.coupon_pa, quote.maturity, settle)
    y = bund_yield_at(quote, start, ctx)
    price = quote.price if start <= ctx.today else clean_price_from_yield(quote.coupon_pa, quote.maturity, settle, y)
    cost_per_100 = price * (1 + hs) + accrued
    nominal = max(0.0, amount - fee) / (cost_per_100 / 100)
    inst = broker.name if broker else "Broker"
    v = Valuation(0.0, amount, fee + nominal * price * hs / 100, quote.maturity, nominal, yield_used=y)
    if accrued:
        v.events.append(tax.IncomeEvent(start, -nominal * accrued / 100, inst, True, source, "accrued_paid", firm))
    coupons = 0.0
    for d in coupon_dates(quote.maturity, settle, quote.maturity):
        c = nominal * quote.coupon_pa / 100
        if c:
            v.events.append(tax.IncomeEvent(d, c, inst, True, source, "coupon", firm))
            coupons += _to_horizon(ctx, c, d, end, source, firm, v)
    gain = nominal - nominal * price * (1 + hs) / 100 - fee
    v.events.append(tax.IncomeEvent(quote.maturity, gain, inst, True, source, "gain", firm))
    v.payments.append((quote.maturity, T("Bund redeemed at par"), nominal))
    v.end_value = _to_horizon(ctx, nominal, quote.maturity, end, source, firm, v) + coupons
    v.nominal = nominal
    v.clean_price = price
    return v


def _fund_years(v, value_at, start, last_year, inst, source, firm, distributing_yield=0.0):
    """Vorabpauschale events for the calendar years held, except the year of sale/redemption.

    Uses the fund price on 1 January and 31 December (also in the purchase year, where the
    1/12 reduction accounts for the months before purchase). `value_at` must extrapolate
    backwards for dates before the purchase."""
    total = 0.0
    for year in range(start.year, last_year + 1):
        value_start, value_end = value_at(date(year, 1, 1)), value_at(date(year, 12, 31))
        dist = value_start * distributing_yield if distributing_yield else 0.0
        months_before = start.month - 1 if year == start.year else 0
        amount = tax.vorabpauschale(year, value_start, value_end, dist, months_before)
        if amount > 0.0049:
            v.events.append(tax.IncomeEvent(date(year + 1, 1, 2), amount, inst, True, source, "vorabpauschale", firm))
            total += amount
    return total


def etf_wam(quote, ctx, start):
    """Remaining weighted average maturity at `start` (years), capped at the time to maturity."""
    to_maturity = years(start, quote.maturity)
    if quote.wam is not None:
        wam0 = quote.wam
    elif quote.duration is not None:
        wam0 = quote.duration * (1 + quote.yield_pa / 100)
    else:
        wam0 = max(0.0, years(ctx.today, quote.maturity) - 0.5)
    return max(0.0, min(to_maturity, wam0 - years(ctx.today, start)))


def tm_etf(quote, amount, start, end, ctx, source, broker, custody_months=0, firm=True):
    """Target-maturity ETF held to the fund's maturity: YTM − TER until the bonds' WAM, then money-market
    rates (€STR − TER) for the cash the fund holds in its final months."""
    hs = HALF_SPREAD["tm_etf"]
    fee = order_fee(broker, amount) + custody_months * (broker.custody_month if broker else 0)
    v0 = max(0.0, amount - fee) / (1 + hs)
    ter = (quote.ter_pa or 0) / 100
    y = tm_etf_yield_at(quote, start, ctx)
    y_net = y / 100 - ter
    mm_net = ctx.estr / 100 - ter
    wam = etf_wam(quote, ctx, start)
    wam_date = start + timedelta(days=round(wam * 365))
    inst = broker.name if broker else "Broker"
    v = Valuation(0.0, amount, fee + v0 * hs, quote.maturity, 0.0, yield_used=y)
    v.notes.append(T("YTM − TER for %(years)s years, then money-market rate until maturity (fund holds cash)",
                     years=f"{wam:.1f}"))

    def accumulated(tau):
        if tau <= wam:
            return (1 + y_net) ** tau
        # The cash the fund holds after its bonds matured earns money-market rates (floating path, no floor).
        cash_leg = ctx.curve.growth(math.log(1 + mm_net), wam_date, start + timedelta(days=round(tau * 365)),
                                    floor=False) if ctx.curve.active else (1 + mm_net) ** (tau - wam)
        return (1 + y_net) ** wam * cash_leg

    if quote.accumulating:
        def value_at(d):
            return v0 * accumulated((d - start).days / 365)
        vap = _fund_years(v, value_at, start, quote.maturity.year - 1, inst, source, firm)
        payout = value_at(quote.maturity)
        distributions = 0.0
    else:
        # Distributing class: approximated as paying out its net yield each year end; price stays at v0.
        def value_at(d):
            return v0
        rate = accumulated(years(start, quote.maturity)) ** (1 / max(years(start, quote.maturity), 1e-9)) - 1
        vap = _fund_years(v, value_at, start, quote.maturity.year - 1, inst, source, firm, distributing_yield=rate)
        distributions = 0.0
        cursor = start
        for year in range(start.year, quote.maturity.year + 1):
            pay_date = min(date(year, 12, 31), quote.maturity)
            d = v0 * rate * years(cursor, pay_date)
            if d > 0.0049:
                v.events.append(tax.IncomeEvent(pay_date, d, inst, True, source, "distribution", firm))
                distributions += _to_horizon(ctx, d, pay_date, end, source, firm, v)
            cursor = pay_date
        payout = v0
    gain = payout - amount - vap
    v.events.append(tax.IncomeEvent(quote.maturity, gain, inst, True, source, "gain", firm))
    v.value_at_maturity = payout
    v.payments.append((quote.maturity, T("ETF matures and pays out"), payout))
    v.end_value = _to_horizon(ctx, payout, quote.maturity, end, source, firm, v) + distributions
    return v


def mm_etf(quote, amount, start, end, ctx, source, broker, custody_months=0, firm=True):
    """Money-market ETF bought now and sold at the horizon: grows at €STR − TER (indicative)."""
    hs = HALF_SPREAD["mm_etf"]
    buy_fee = order_fee(broker, amount) + custody_months * (broker.custody_month if broker else 0)
    v0 = max(0.0, amount - buy_fee) / (1 + hs)
    y = (ctx.estr - (quote.ter_pa or 0)) / 100
    inst = broker.name if broker else "Broker"

    def value_at(d):
        if ctx.curve.active and d > start:  # €STR follows the rate assumption (no floor: it was negative before)
            return v0 * ctx.curve.growth(math.log(1 + y), start, d, floor=False)
        return v0 * (1 + y) ** ((d - start).days / 365)

    gross = value_at(end)
    sell_fee = order_fee(broker, gross)
    proceeds = gross * (1 - hs) - sell_fee
    v = Valuation(proceeds, amount, buy_fee + sell_fee + v0 * hs + gross * hs, None, proceeds, yield_used=ctx.estr)
    vap = _fund_years(v, value_at, start, end.year - 1, inst, source, firm)
    v.events.append(tax.IncomeEvent(end, proceeds - amount - vap, inst, True, source, "gain", firm))
    return v


# --- risk (plan v2 §1.9) -----------------------------------------------------------------------

def bund_shock_loss(quote, nominal, sale_date, base_yield, shock_pp):
    """Loss in € if the Bund is sold on `sale_date` after its yield rose by `shock_pp` (full repricing)."""
    settle = add_business_days(sale_date, SETTLEMENT_DAYS)
    if settle >= quote.maturity:
        return 0.0
    p0 = clean_price_from_yield(quote.coupon_pa, quote.maturity, settle, base_yield)
    p1 = clean_price_from_yield(quote.coupon_pa, quote.maturity, settle, base_yield + shock_pp)
    return (p1 - p0) * nominal / 100


def etf_shock_loss(value, remaining_duration, shock_pp):
    """Duration approximation on a zero-coupon proxy."""
    return -max(0.0, remaining_duration) * shock_pp / 100 * value


def month_dates(today, months):
    """Dates of the monthly savings instalments 1..months (one per month boundary)."""
    return [add_months(today, k) for k in range(1, months + 1)]
