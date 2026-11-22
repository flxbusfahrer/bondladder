"""Data for the investment-universe page (plan §4). Uses the optimizer's own filter
(optimizer.universe_quotes), so the counts shown here can't drift from what the ladder may use."""
import math
from collections import defaultdict

from planner import curves, engine, ladder_service, optimizer
from django.utils.translation import gettext_lazy as _

from core.texts import T
from planner.optimizer import notch
from products.loader import active_snapshot

ASSET_TYPES = [engine.CALL_MONEY, engine.FIXED_DEPOSIT, engine.BUND, engine.TM_ETF, engine.MM_ETF]
ASSET_HELP = {
    engine.CALL_MONEY: _("Always included: needed for short periods, small amounts and money waiting for a goal date."),
    engine.FIXED_DEPOSIT: _("Fixed rate for a fixed term at an insured bank; usually no early exit."),
    engine.BUND: _("German government bonds, bought at a broker and held to maturity."),
    engine.TM_ETF: _("Bond funds that pay out and close in a set year."),
    engine.MM_ETF: _("Funds that earn roughly the ECB overnight rate (€STR); sold any day."),
}
COUNTRY_NAMES = {
    "AT": _("Austria"), "BE": _("Belgium"), "BG": _("Bulgaria"), "CY": _("Cyprus"), "CZ": _("Czechia"), "DE": _("Germany"),
    "DK": _("Denmark"), "EE": _("Estonia"), "ES": _("Spain"), "FI": _("Finland"), "FR": _("France"), "GR": _("Greece"),
    "HR": _("Croatia"), "HU": _("Hungary"), "IE": _("Ireland"), "IT": _("Italy"), "LI": _("Liechtenstein"), "LT": _("Lithuania"),
    "LU": _("Luxembourg"), "LV": _("Latvia"), "MT": _("Malta"), "NL": _("Netherlands"), "NO": _("Norway"), "PL": _("Poland"),
    "PT": _("Portugal"), "RO": _("Romania"), "SE": _("Sweden"), "SI": _("Slovenia"), "SK": _("Slovakia"),
}
BANDS = [("AAA", "AAA"), ("AA", _("AA range")), ("A", _("A range")), ("BBB", _("BBB and below"))]


def band(rating):
    if rating == "AAA":
        return "AAA"
    for prefix in ("AA", "A"):
        if rating.startswith(prefix) and not rating.startswith(prefix + "A"):
            return prefix
    return "BBB"


def countries(market):
    """[{code, name, rating, count}] of the bank deposits in the data (broker cash excluded)."""
    found = defaultdict(lambda: {"count": 0, "rating": ""})
    for q in market.quotes:
        if q.type in (engine.FIXED_DEPOSIT, engine.CALL_MONEY) and q.country and not optimizer.is_broker_cash(q):
            item = found[q.country]
            item["count"] += 1
            item["rating"] = item["rating"] or q.rating
    out = [{"code": c, "name": COUNTRY_NAMES.get(c, c), **v} for c, v in found.items()]
    return sorted(out, key=lambda c: (notch(c["rating"]), c["name"]))


def page_data(user, prefs):
    """Everything the page shows besides the form: per-type counts, countries by rating band, and what
    each goal can still use. None without product data."""
    snapshot = active_snapshot()
    if snapshot is None:
        return None
    market = ladder_service.market_from_snapshot(snapshot)
    products, broker_cash = optimizer.universe_quotes(market, prefs)
    counts = defaultdict(int)
    for q in products + broker_cash:
        counts[q.type] += 1
    country_list = countries(market)
    for c in country_list:
        c["below_min"] = notch(c["rating"]) > notch(prefs.min_rating)
    bands = [(label, [c for c in country_list if band(c["rating"]) == key]) for key, label in BANDS]
    goals = []
    for g in user.goals.filter(status="active"):
        allowed = engine.ALLOWED_INSTRUMENTS[engine.LIQUID if g.target_date is None else g.liquidity]
        usable = [t for t in ASSET_TYPES if t in allowed and counts[t] > 0]
        from planner.forms import TYPE_NAMES

        goals.append({"goal": g, "types": [str(TYPE_NAMES[t]) for t in usable]})
    return {
        "counts": {t: counts[t] for t in ASSET_TYPES},
        "bands": [(label, items) for label, items in bands if items],
        "goals": goals,
        "no_call_money": counts[engine.CALL_MONEY] == 0,
        "snapshot": snapshot,
    }


# --- rates for future investments: the yield-curve panel (plan §5.5) -----------------------------

CHART_W, CHART_H, PAD_L, PAD_R, PAD_T, PAD_B = 1100, 300, 52, 16, 16, 34


def official_curve(snapshot, code):
    yc = ladder_service.curve_for(snapshot, code) if snapshot else None
    if yc is None:
        return None
    return {"code": yc.code, "name": yc.name, "as_of": yc.as_of, "source": yc.source, "quote_type": yc.quote_type,
            "freq": yc.coupon_frequency, "short_rate": float(yc.short_rate) if yc.short_rate is not None else None,
            "points": [(float(t), float(y)) for t, y in yc.points], "short_name": yc.short_rate_name or "Overnight"}


def effective_curve(settings_obj, official):
    """The user's edited curve if there is one, else the official one: {short_rate, points}."""
    c = settings_obj.custom_curve or {}
    if c.get("points"):
        return {"short_rate": c.get("short_rate"), "points": [(float(t), float(y)) for t, y in c["points"]]}
    return {"short_rate": official["short_rate"], "points": official["points"]}


def _overnight_from_cc(cc):
    return 360 * (math.exp(cc / 365) - 1) * 100


def curve_panel(settings_obj, snapshot):
    """Table rows, fit quality and SVG geometry for the curve editor."""
    official = official_curve(snapshot, settings_obj.curve_code)
    if official is None:
        return None
    mine = effective_curve(settings_obj, official)
    fit = curves.fit_curve(mine["points"], official["quote_type"], official["freq"], mine["short_rate"])
    fit_official = curves.fit_curve(official["points"], official["quote_type"], official["freq"],
                                    official["short_rate"])
    rows = [{"key": "short", "label": T("Overnight (%(name)s)", name=official["short_name"]), "tenor": 0.0, "short": "",
             "official": official["short_rate"],
             "mine": mine["short_rate"], "fitted": _overnight_from_cc(fit.zero(curves.SHORT_TENOR))}]
    official_by_t = dict(official["points"])
    for t, y in mine["points"]:
        fitted = fit.par_yield(t, official["freq"]) if official["quote_type"] == "par" else curves.to_annual(fit.zero(t))
        rows.append({"key": f"p{int(t) if float(t).is_integer() else t}", "tenor": float(t), "short": f"{t:g}",
                     "label": T("%(n)s year", n=f"{t:g}") if t == 1 else T("%(n)s years", n=f"{t:g}"),
                     "official": official_by_t.get(t), "mine": y, "fitted": fitted})
    for r in rows:
        r["diff_bp"] = (r["fitted"] - r["mine"]) * 100 if r["mine"] is not None else None
    custom = bool((settings_obj.custom_curve or {}).get("points"))
    ois = snapshot.curves.filter(code=ladder_service.OIS_CURVE).first() if snapshot else None
    ois_fit = curves.fit_curve([(float(t), float(y)) for t, y in ois.points], "ois", 1,
                               float(ois.short_rate) if ois.short_rate is not None else None) if ois else None
    stale = custom and settings_obj.custom_curve_base_as_of and settings_obj.custom_curve_base_as_of < official["as_of"]
    example = {"z1": curves.to_annual(fit.zero(1)), "z2": curves.to_annual(fit.zero(2)),
               "f12": curves.to_annual(fit.forward(1, 2))}
    # Inputs for static/js/yield_curve.js (drag the points; the same Nelson-Siegel fit runs live in the browser).
    script = {
        "rows": [{"key": r["key"], "tenor": r["tenor"],
                  "label": r["label"], "value": r["mine"], "official": r["official"]} for r in rows],
        # Always sent: the chart shows the official curve as soon as the user's values differ from it.
        "official": {"short": official["short_rate"], "points": official["points"]},
        "quoteType": official["quote_type"], "freq": official["freq"], "tau": curves.TAU,
        "shortTenor": curves.SHORT_TENOR, "shortWeight": curves.SHORT_WEIGHT,
        # The €STR swap curve (reference only, not editable): sampled spot rates for the chart, unshifted. The
        # chart adds the user's deviation from the official curve (yield_curve.js, like _chart below).
        "floating": [[i / 10, curves.to_annual(ois_fit.zero(max(i / 10, curves.SHORT_TENOR)))] for i in range(101)]
        if ois_fit else None,
        "text": {"shifted": str(_("Shifted by %s bp in total, not saved yet."))},
    }
    return {"official": official, "rows": rows, "rmse_bp": fit.rmse_bp, "custom": custom, "stale": stale,
            "chart": _chart(fit, fit_official, rows, ois_fit, show_official=custom), "example": example, "script": script,
            "ois": {"name": ois.name, "as_of": ois.as_of} if ois else None}


def floating_shifted(ois_fit, fit, official_fit, x):
    """€STR swap spot rate (annual %) at x years, moved by the user's deviation from the official curve at the
    same maturity (continuously compounded). A parallel shift of the curve moves it by the same amount."""
    m = max(x, curves.SHORT_TENOR)
    return curves.to_annual(ois_fit.zero(m) + fit.zero(m) - official_fit.zero(m))


def _chart(fit, official_fit, rows, ois_fit=None, show_official=False):
    """Server-drawn chart (without JavaScript): the fitted spot curve, the entered points, the €STR swap curve
    (moved with the user's edits) and, if the user edited the curve, the official spot curve.
    static/js/yield_curve.js redraws it interactively."""
    xs = [i / 10 for i in range(0, 101)]  # 0..10 years
    spot = [(x, curves.to_annual(fit.zero(max(x, curves.SHORT_TENOR)))) for x in xs]
    off = [(x, curves.to_annual(official_fit.zero(max(x, curves.SHORT_TENOR)))) for x in xs] if show_official else []
    flo = [(x, floating_shifted(ois_fit, fit, official_fit, x)) for x in xs] if ois_fit else []
    dots = [(r["tenor"], r["mine"], r["label"]) for r in rows
            if r["mine"] is not None]
    values = [y for _, y in spot + off + flo] + [y for _, y, _ in dots]
    lo, hi = math.floor(min(values) * 4) / 4, math.ceil(max(values) * 4) / 4
    if hi - lo < 0.5:
        hi = lo + 0.5

    def px(x, y):
        return (PAD_L + x / 10 * (CHART_W - PAD_L - PAD_R),
                PAD_T + (hi - y) / (hi - lo) * (CHART_H - PAD_T - PAD_B))

    def line(points):
        return " ".join(f"{a:.1f},{b:.1f}" for a, b in (px(x, y) for x, y in points))

    step = 0.25 if hi - lo <= 1.5 else 0.5
    ticks_y, v = [], lo
    while v <= hi + 1e-9:
        ticks_y.append((round(v, 2), px(0, v)[1]))
        v += step
    ticks_x = [(t, px(t, lo)[0]) for t in range(0, 11, 2)]
    return {
        "w": CHART_W, "h": CHART_H, "left": PAD_L, "right": CHART_W - PAD_R, "bottom": CHART_H - PAD_B,
        "spot": line(spot), "official": line(off) if off else "", "floating": line(flo) if flo else "",
        "dots": [{"x": px(x, y)[0], "y": px(x, y)[1], "label": label, "value": y} for x, y, label in dots],
        "ticks_y": ticks_y, "ticks_x": ticks_x,
    }
