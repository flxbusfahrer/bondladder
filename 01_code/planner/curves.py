"""Yield curves and the rate assumption for future investments (plan §5). Pure Python.

Conventions: internally every rate is a continuously compounded decimal (cc); inputs (Bundesbank
par yields, product quotes) are annual-compounding percent and converted once on the way in, and
results go back out as annual percent. Time is in years of 365 days from today (t0).

Curve construction
- Par yields with coupon frequency m (Bundesbank Federal securities: m = 1) are bootstrapped to zero
  rates; missing tenors on the coupon grid are interpolated linearly in the par yields.
- The short end is the overnight rate (€STR, ACT/360), converted to cc and placed at 1 day with extra
  weight: it largely sets the forward rates of the first year. Basis caveat: €STR is unsecured
  interbank, Bunds are sovereign; the small basis is accepted.
- Nelson & Siegel (1987) with the decay fixed as in Diebold & Li (2006) (λ = 0.0609 per month, so the
  curvature loading peaks at about 2.5 years): z(m) = β0 + β1·L1(m) + β2·L2(m), fitted by weighted
  least squares (3 × 3 normal equations). Instantaneous forward f(m) = β0 + β1·e^(−m/τ) + β2·(m/τ)·e^(−m/τ).

Rate assumption (RateModel)
- Z is the official curve (prices today's spreads), Ẑ the user's curve (the official one unless edited).
- "constant": a rate for tenor τ fixed at a later date s is Ẑ(τ) (the curve stays as it is);
- "forward": it is the forward rate f̂(s, s+τ) implied by Ẑ (Fama & Bliss 1987; contains a term premium).
- A product keeps its spread over Z: rate later = quote today + [rate on Ẑ at s] − [rate on Z today].
"""
import bisect
import math
from dataclasses import dataclass, field
from datetime import date

DL_LAMBDA_MONTHLY = 0.0609
TAU = 1 / (12 * DL_LAMBDA_MONTHLY)  # ≈ 1.37 years
SHORT_TENOR = 1 / 365
SHORT_WEIGHT = 4.0
ONE_MONTH = 1 / 12
CONSTANT, FORWARD = "constant", "forward"
GRID_MONTHS = 12 * 30


def to_cc(annual_pct):
    return math.log(1 + annual_pct / 100)


def to_annual(cc):
    return (math.exp(cc) - 1) * 100


def overnight_to_cc(simple_pct_act360):
    """Overnight money-market rate (simple, ACT/360) → continuously compounded p.a."""
    return 365 * math.log(1 + simple_pct_act360 / 100 / 360)


def years_between(a, b):
    return (b - a).days / 365


def bootstrap_par(points, freq=1):
    """[(years, par yield %)] with coupon frequency `freq` → [(years, zero rate cc)] at the input tenors."""
    pts = sorted((float(t), float(y)) for t, y in points)
    if not pts:
        return []
    step = 1 / freq
    n_max = int(round(pts[-1][0] * freq))
    tenors = [t for t, _ in pts]

    def par_at(t):  # linear in par yields, flat outside
        if t <= tenors[0]:
            return pts[0][1]
        if t >= tenors[-1]:
            return pts[-1][1]
        i = bisect.bisect_left(tenors, t)
        (t0, y0), (t1, y1) = pts[i - 1], pts[i]
        return y0 + (y1 - y0) * (t - t0) / (t1 - t0)

    dfs, zeros = [], {}
    for k in range(1, n_max + 1):
        t = k * step
        c = par_at(t) / 100 / freq
        df = (1 - c * sum(dfs)) / (1 + c)
        dfs.append(df)
        zeros[round(t, 6)] = -math.log(df) / t
    return [(t, zeros[round(t, 6)]) for t in tenors if round(t, 6) in zeros]


def _loadings(m):
    x = m / TAU
    l1 = 1.0 if x < 1e-9 else (1 - math.exp(-x)) / x
    return 1.0, l1, l1 - math.exp(-x)


def _solve3(a, b):
    """Gaussian elimination with partial pivoting for a 3 × 3 system."""
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for col in range(3):
        piv = max(range(col, 3), key=lambda r: abs(m[r][col]))
        m[col], m[piv] = m[piv], m[col]
        if abs(m[col][col]) < 1e-14:
            raise ValueError("singular system")
        for r in range(3):
            if r != col:
                f = m[r][col] / m[col][col]
                m[r] = [m[r][j] - f * m[col][j] for j in range(4)]
    return [m[i][3] / m[i][i] for i in range(3)]


@dataclass(frozen=True)
class NelsonSiegel:
    beta: tuple = (0.0, 0.0, 0.0)
    inputs: tuple = ()  # ((years, observed zero cc, weight), ...)

    @classmethod
    def fit(cls, zero_points, short_rate_cc=None):
        """Weighted least squares on [(years, zero cc)] (+ the overnight anchor)."""
        obs = [(float(t), z, 1.0) for t, z in zero_points]
        if short_rate_cc is not None:
            obs.insert(0, (SHORT_TENOR, short_rate_cc, SHORT_WEIGHT))
        if not obs:
            return cls()
        if len(obs) < 3:  # not enough points for three factors: a flat curve at the mean
            mean = sum(z * w for _, z, w in obs) / sum(w for _, _, w in obs)
            return cls((mean, 0.0, 0.0), tuple(obs))
        ata = [[0.0] * 3 for _ in range(3)]
        atb = [0.0] * 3
        for t, z, w in obs:
            l = _loadings(t)
            for i in range(3):
                atb[i] += w * l[i] * z
                for j in range(3):
                    ata[i][j] += w * l[i] * l[j]
        return cls(tuple(_solve3(ata, atb)), tuple(obs))

    def zero(self, m):
        l = _loadings(max(m, 0.0))
        return sum(b * x for b, x in zip(self.beta, l))

    def inst_forward(self, m):
        x = max(m, 0.0) / TAU
        b0, b1, b2 = self.beta
        return b0 + b1 * math.exp(-x) + b2 * x * math.exp(-x)

    def forward(self, m1, m2):
        """Forward rate (cc) between m1 and m2 years: [z(m2)·m2 − z(m1)·m1] / (m2 − m1)."""
        if m2 - m1 < 1e-9:
            return self.inst_forward(m1)
        return (self.zero(m2) * m2 - self.zero(m1) * m1) / (m2 - m1)

    def discount(self, m):
        return math.exp(-self.zero(m) * m)

    def par_yield(self, n, freq=1):
        """Annual-coupon par yield (%) for n years implied by the fitted curve."""
        k = int(round(n * freq))
        if k < 1:
            return to_annual(self.zero(n))
        dfs = [self.discount(i / freq) for i in range(1, k + 1)]
        return (1 - dfs[-1]) / sum(dfs) * freq * 100

    @property
    def rmse_bp(self):
        pts = [(t, z) for t, z, _ in self.inputs]
        if not pts:
            return 0.0
        return 1e4 * math.sqrt(sum((self.zero(t) - z) ** 2 for t, z in pts) / len(pts))


FLAT_CURVE = NelsonSiegel()


def money_market_to_cc(simple_pct, years):
    """A money-market rate (simple interest, ACT/360) for `years` (of 365 days) → continuously compounded."""
    return math.log(1 + simple_pct / 100 * years * 365 / 360) / years


def fit_curve(points, quote_type="par", freq=1, short_rate=None):
    """Official or user points → fitted curve. `short_rate`: overnight % (ACT/360) or None.

    quote_type: "par" (coupon-bond par yields, bootstrapped), "zero" (annual zero yields) or "ois" (€STR swaps:
    money-market rates below 1 year, annual-fixed par swap rates from 1 year on, bootstrapped like par bonds)."""
    if not points and short_rate is None:
        return FLAT_CURVE
    if quote_type == "ois":
        mm = [(float(t), money_market_to_cc(float(y), float(t))) for t, y in points if float(t) < 1]
        zeros = mm + bootstrap_par([(t, y) for t, y in points if float(t) >= 1], 1)
    elif quote_type == "par":
        zeros = bootstrap_par(points, freq)
    else:
        zeros = [(float(t), to_cc(float(y))) for t, y in points]
    return NelsonSiegel.fit(zeros, overnight_to_cc(short_rate) if short_rate is not None else None)


@dataclass(eq=False)  # identity semantics: holds a cache, used as a default value
class RateModel:
    """How rates that apply after today are assumed (plan §5.2). One object per optimizer run.

    `today` None = legacy behaviour (constant official curve measured from the reference date), used where
    no rate assumption applies (e.g. unit tests of a single valuation)."""

    official: NelsonSiegel = FLAT_CURVE
    user: NelsonSiegel | None = None  # None = the official curve
    mode: str = CONSTANT
    today: date | None = None
    floating: NelsonSiegel | None = None  # €STR swap (OIS) curve for floating rates; None = the official curve
    cache: dict = field(default_factory=dict, repr=False)

    def __post_init__(self):
        self._build_floating_index()

    @property
    def curve(self):
        return self.user or self.official

    @property
    def custom(self):
        return self.user is not None

    @property
    def active(self):
        """True if anything differs from "today's rates stay" on the official curve."""
        return self.today is not None and (self.mode == FORWARD or self.custom)

    # --- securities and deposits -----------------------------------------------------------------
    def _rate_at(self, d, maturity):
        """Annual % assumed at date d for a zero bond maturing at `maturity` (Ẑ-based; Z for today)."""
        if self.today is None:
            return to_annual(self.official.zero(max(0.0, years_between(d, maturity))))
        if d <= self.today:
            return to_annual(self.official.zero(max(0.0, years_between(self.today, maturity))))
        if self.mode == FORWARD:
            return to_annual(self.curve.forward(years_between(self.today, d), years_between(self.today, maturity)))
        return to_annual(self.curve.zero(max(0.0, years_between(d, maturity))))

    def shift(self, maturity, ref, start):
        """Percentage points to add to a yield quoted at `ref` (for maturity `maturity`) for a purchase at
        `start`. Same signature as the former static-curve shift (roll-down)."""
        if start <= ref or maturity <= start:
            return 0.0
        return self._rate_at(start, maturity) - self._rate_at(ref, maturity)

    def deposit_shift(self, start, term_years):
        """pp to add to today's rate of a deposit with this term opened at `start` (constant spread over Z)."""
        if self.today is None or start <= self.today or term_years <= 0:
            return 0.0
        a = years_between(self.today, start)
        if self.mode == FORWARD:
            later = self.curve.forward(a, a + term_years)
        else:
            later = self.curve.zero(term_years)
        return to_annual(later) - to_annual(self.official.zero(term_years))

    def user_forward_premium(self, start, maturity):
        """In forward mode: the user's forward minus the official forward (pp), 0 without an edited curve."""
        if not self.custom or self.today is None or start <= self.today:
            return 0.0
        a, b = years_between(self.today, start), years_between(self.today, maturity)
        return to_annual(self.curve.forward(a, b)) - to_annual(self.official.forward(a, b))

    # --- floating rates (call money, parked payouts, money-market) --------------------------------
    def _phi(self, t):
        """cc spread added to a floating rate t years from today (0 at t ≤ 0).

        Floating products (call money, money-market ETFs) are €STR-linked, so their market path comes from the
        €STR swap (OIS) curve if one is loaded, else from the official government curve. An edited curve adds the
        user's deviation from the official one (in both modes)."""
        if t <= 0:
            return 0.0
        user_dev = 0.0
        if self.custom:
            user_dev = (self.user.forward(t, t + ONE_MONTH) - self.official.forward(t, t + ONE_MONTH)
                        if self.mode == FORWARD else self.user.zero(ONE_MONTH) - self.official.zero(ONE_MONTH))
        if self.mode == FORWARD:
            base = self.floating or self.official
            return base.forward(t, t + ONE_MONTH) - base.zero(ONE_MONTH) + user_dev
        return user_dev

    def _build_floating_index(self):
        """Cumulative shift S(t) = ∫0^t φ on a monthly grid (φ constant within a month, midpoint value)."""
        self._flat = not self.active
        self._grid_s, self._phis = [0.0], []
        if self._flat:
            self._min_phi = 0.0
            return
        s = 0.0
        for k in range(GRID_MONTHS):
            phi = self._phi((k + 0.5) / 12)
            self._phis.append(phi)
            s += phi / 12
            self._grid_s.append(s)
        self._min_phi = min(self._phis)

    def _cum(self, t):
        if self._flat or t <= 0:
            return 0.0
        k = min(int(t * 12), GRID_MONTHS - 1)
        return self._grid_s[k] + self._phis[k] * (t - k / 12)

    def growth(self, base_cc, start, end, floor=True):
        """Growth factor of a floating position earning base_cc (+ φ) from start to end; retail rates are
        floored at 0 % (`floor`). Exactly (1 + r)^T when no rate assumption applies."""
        t_len = max(0, (end - start).days) / 365
        if t_len <= 0:
            return 1.0
        if self._flat:
            return math.exp(base_cc * t_len)
        a = max(0.0, years_between(self.today, start))
        b = a + t_len
        if not floor or base_cc + min(self._min_phi, 0.0) >= 0:
            return math.exp(base_cc * t_len + self._cum(b) - self._cum(a))
        total, t = 0.0, a
        while t < b - 1e-12:
            nxt = min(b, (int(t * 12) + 1) / 12)
            total += max(0.0, base_cc + self._phi((t + nxt) / 2)) * (nxt - t)
            t = nxt
        return math.exp(total)

    def floating_rate(self, base_annual_pct, when):
        """Annual % a floating product quoted at base today is assumed to pay at date `when` (for display)."""
        if self._flat or when <= self.today:
            return base_annual_pct
        return to_annual(to_cc(base_annual_pct) + self._phi(years_between(self.today, when)))


def legacy(points):
    """The former valuation.Curve: constant official curve, no rate assumption (today unknown)."""
    return RateModel(fit_curve(points))
