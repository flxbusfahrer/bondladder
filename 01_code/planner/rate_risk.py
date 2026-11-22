"""Interest rate risk: rate scenarios, the stress test of the current plan and the recommendation. Pure Python.

- A scenario is an overlay on the plan's own rate assumption (planner.curves.Overlay): moves on absolute dates,
  surprises against what the market prices, retail rates following with pass-through (beta).
- Stress test ("your plan in this scenario"): the same products, brokers, dates and amounts, revalued. Held and
  firm rungs keep their terms; planned purchases, re-investments and floating money get the scenario's rates.
  Delta revaluation: every rung is valued with the same harness in both worlds and only the difference is added
  to the plan's own figures, so approximations of the harness cancel.
- Recommendation: the optimizer's plan under the scenario (perfect foresight), shown next to what it costs if
  rates stay or move the other way (regret table). Only proposed if it gains at least the new-account hurdle.
Not a forecast, not investment advice.
"""
from collections import defaultdict
from dataclasses import dataclass, field, replace
from datetime import date

from core.texts import T, code_of, english, join_lazy
from planner import curves, tax, valuation as val
from planner.engine import BUND, CALL_MONEY, FIXED_DEPOSIT, MM_ETF, TM_ETF, months_of_saving
from planner import optimizer as opt

MAX_EVENTS = 6
FIXED_TYPES = (FIXED_DEPOSIT, BUND, TM_ETF)
FLOATING_TYPES = (CALL_MONEY, MM_ETF)

# name -> (label, [(months from today, bp)], shape)
PRESETS = {
    "hikes": ("ECB raises 4 × 25 bp", [(6, 25), (12, 25), (24, 25), (36, 25)], curves.POLICY),
    "cuts": ("ECB cuts 4 × 25 bp", [(6, -25), (12, -25), (24, -25), (36, -25)], curves.POLICY),
    "up100": ("+1 pp shock in 6 months", [(6, 100)], curves.PARALLEL),
    "down100": ("−1 pp shock in 6 months", [(6, -100)], curves.PARALLEL),
}


# --- scenario data (stored as JSON in LadderSettings.rate_scenario) -------------------------------

def preset_events(name, today):
    _, steps, shape = PRESETS[name]
    return [{"date": val.add_months(today, m).isoformat(), "shape": shape, "bp": bp} for m, bp in steps]


def overlay_from(data):
    """{events: [{date, shape, bp | deltas}], beta_term, beta_call} → curves.Overlay (None if empty)."""
    if not data or not data.get("events"):
        return None
    events = []
    for e in data["events"]:
        shape = e.get("shape", curves.POLICY)
        deltas = tuple(sorted((float(t), float(b)) for t, b in e.get("deltas") or ()))
        events.append(curves.RateEvent(date.fromisoformat(e["date"]), shape, float(e.get("bp") or 0), deltas))
    events.sort(key=lambda e: e.date)
    return curves.Overlay(tuple(events), float(data.get("beta_term", curves.BETA_TERM_DEFAULT)),
                          float(data.get("beta_call", curves.BETA_CALL_DEFAULT)))


def past_events(data, today):
    """Events whose date has passed: they no longer count (the market data has the actual rates)."""
    return [e for e in (data or {}).get("events", []) if date.fromisoformat(e["date"]) <= today]


def market_priced_bp(model, d, tenor=0.25):
    """How much the market already expects the `tenor` rate to have moved by date d: forward f(s, s+τ) − z(τ)
    on the official curve, in bp (a scenario on top of "forward" is a surprise against this)."""
    s = curves.years_between(model.today, d)
    if s <= 0:
        return 0.0
    off = model.official
    return (curves.to_annual(off.forward(s, s + tenor)) - curves.to_annual(off.zero(tenor))) * 100


# --- revaluation -----------------------------------------------------------------------------------

@dataclass
class World:
    """One revaluation of a ladder's rungs under a set of preferences (rate assumption ± scenario)."""
    values: dict  # rung key -> end value (before tax)
    tax: dict  # rung key -> tax attributed
    planner: object
    amounts: dict = field(default_factory=dict)  # rung key -> amount invested (re-investments scale with the parent)


def _world(ladder, market, prefs, profile, today):
    planner = opt._Planner(market, prefs, profile, today)
    planner.held_accounts = {r.option.account for r in ladder.rungs if r.held}
    planner.opened = [a for a in ladder.accounts_new]
    planner.update_parking()
    values, events, orig, amounts = {}, [], {}, {}
    for plan in ladder.reserves + ladder.goals:
        by_key = {r.key: r for r in plan.rungs}
        for r in plan.rungs:
            orig[r.key] = r.end_value
            q, o = r.quote, r.option
            if r.held:
                release = val.add_business_days(r.maturity, 2)
                payout = o.valuation.value_at_maturity
                values[r.key] = payout * planner.cash.growth(r.maturity, r.end) if r.end > release else r.end_value
                events += o.valuation.events
                continue
            if q is None:  # current account at 0 %
                values[r.key] = r.amount
                continue
            amount = r.amount
            parent = by_key.get(r.tranche.parent) if r.tranche.kind == "reinvest" else None
            if parent is not None and orig.get(parent.key):
                amount *= values[parent.key] / orig[parent.key]
            amounts[r.key] = amount
            if parent is not None and parent.parked_after and q.type == CALL_MONEY:
                v = val.call_money(q, amount, r.start, r.end, planner.ctx(), r.key, True, guarantee_months=0)
            else:
                v = planner.value(q, amount, r.start, r.end, o.broker, r.key, True, plan.is_reserve)
            values[r.key] = v.end_value
            events += v.events
    report = tax.assess(events, profile)
    return World(values, dict(report.tax_by_source), planner, amounts)


def _part(rung):
    if rung.quote is not None and rung.quote.type in FLOATING_TYPES:
        return "floating"
    if rung.tranche.kind == "reinvest":
        return "reinvest"
    if rung.status == "planned":
        return "planned"
    return "locked"


@dataclass
class GoalImpact:
    name: str
    key: str
    due: date | None
    target: float
    is_reserve: bool
    dated: bool
    base_after: float  # the plan's own value after tax (dated goals), guaranteed value (payments), or interest
    after: float  # the same in the scenario
    parts: dict = field(default_factory=dict)  # before tax: planned / reinvest / floating / locked
    monthly_needed: float = 0.0  # extra monthly saving to close a scenario shortfall

    @property
    def delta(self):
        return self.after - self.base_after

    @property
    def shortfall(self):
        return max(0.0, self.target - self.after) if self.dated else 0.0

    @property
    def surplus(self):
        return self.after - self.target if self.dated else self.after


@dataclass
class Impact:
    goals: list
    free: float  # money not needed for any goal (unchanged by the revaluation)

    @property
    def net(self):
        """One figure to compare plans: surplus (+) or shortfall (−) on the goal dates after tax, plus interest of
        undated goals over the valuation window, plus money not needed for goals (simplification: amounts on
        different dates are added up)."""
        return sum(g.surplus for g in self.goals) + self.free

    @property
    def delta(self):
        return sum(g.delta for g in self.goals)


def _attribute(plan, w0, w1):
    """Split the change of the goal's value (before tax) by where it comes from. A re-investment's change is partly
    inherited from its parent's payout; that part goes up the chain to the rung it comes from."""
    by_key = {r.key: r for r in plan.rungs}
    parts = defaultdict(float)

    def split(r, total):
        d = w1.values[r.key] - w0.values[r.key]
        if abs(d) < 1e-12:
            return
        a0, a1 = w0.amounts.get(r.key, r.amount), w1.amounts.get(r.key, r.amount)
        inherited = (a1 - a0) * (w1.values[r.key] / a1 if a1 else 1.0)
        scale = total / d
        parts[_part(r)] += (d - inherited) * scale
        parent = by_key.get(r.tranche.parent) if r.tranche.kind == "reinvest" else None
        if parent is not None and abs(inherited) > 1e-12:
            split(parent, inherited * scale)

    for r in plan.rungs:
        if r.reinvested_into is None:
            split(r, w1.values[r.key] - w0.values[r.key])
    return dict(parts)


def _plan_figure(plan, values, taxes):
    """Value after tax on the goal date (dated goals), the value (payments, floating at 0 %), or the interest
    after tax over the valuation window (undated goals such as the buffer)."""
    final = [r for r in plan.rungs if r.reinvested_into is None]
    value = sum(values[r.key] for r in final)
    t = sum(taxes.get(r.key, 0.0) for r in plan.rungs)
    if plan.is_reserve:
        return value
    if not plan.goal.earliest_date:
        return value - plan.invested - t
    return value - t


def _own_figure(plan):
    if plan.is_reserve:
        return plan.value if plan.guaranteed is None else plan.guaranteed
    if not plan.goal.earliest_date:
        return plan.interest_after_tax
    return plan.after_tax


def impact(ladder, market, prefs_own, prefs_world, profile, today, own_world=None):
    """The ladder (built with `prefs_own`) revalued with `prefs_world`: its own figures + (world − own world)."""
    w0 = own_world or _world(ladder, market, prefs_own, profile, today)
    w1 = w0 if prefs_world == prefs_own else _world(ladder, market, prefs_world, profile, today)
    goals = []
    for plan in ladder.reserves + ladder.goals:
        own = _own_figure(plan)
        diff = _plan_figure(plan, w1.values, w1.tax) - _plan_figure(plan, w0.values, w0.tax)
        parts = _attribute(plan, w0, w1)
        g = GoalImpact(plan.goal.name, plan.key, plan.goal.earliest_date, float(plan.goal.amount), plan.is_reserve,
                       bool(plan.goal.earliest_date), own, own + diff, dict(parts))
        if g.dated and not g.is_reserve and g.shortfall > 0.5:
            months = val.month_dates(today, max(0, months_of_saving(today, plan.due) - 1))
            annuity = sum(w1.planner.cash.growth(d, plan.due) for d in months)
            g.monthly_needed = g.shortfall / annuity if annuity else g.shortfall
        goals.append(g)
    return Impact(goals, ladder.free_total)


# --- recommendation -----------------------------------------------------------------------------

@dataclass
class Comparison:
    current: dict  # world -> Impact (base, scenario, opposite)
    recommended: dict | None
    gain: float  # recommended − current in the scenario (net)
    hurdle: float
    same_plan: bool

    @property
    def recommend(self):
        """Only if the gain (as shown, whole euros) reaches the new-account hurdle."""
        return self.recommended is not None and not self.same_plan and round(self.gain) >= self.hurdle

    @property
    def regret_base(self):
        return self.regret("base")

    def regret(self, world):
        """Recommended − current in a world (negative = what following the scenario costs if it doesn't happen)."""
        if self.recommended is None:
            return 0.0
        return self.recommended[world].net - self.current[world].net


def worlds(prefs, ov):
    base = replace(prefs, scenario=None)
    return {"base": base, "scenario": replace(prefs, scenario=ov), "opposite": replace(prefs, scenario=ov.opposite())}


def compare(current, recommended, market, prefs_current, ov, profile, today):
    """Regret table: both plans in the base case (the assumption without scenario), the scenario and the opposite
    scenario. `current` was built with `prefs_current` (it may already follow a scenario)."""
    ws = worlds(prefs_current, ov)
    own_cur = _world(current, market, prefs_current, profile, today)
    cur = {k: impact(current, market, prefs_current, p, profile, today, own_cur) for k, p in ws.items()}
    rec = None
    same = recommended is None or _signature(current) == _signature(recommended)
    if recommended is not None:
        own_rec = _world(recommended, market, ws["scenario"], profile, today)
        rec = {k: impact(recommended, market, ws["scenario"], p, profile, today, own_rec) for k, p in ws.items()}
    gain = rec["scenario"].net - cur["scenario"].net if rec else 0.0
    return Comparison(cur, rec, gain, prefs_current.hurdle, same)


def _signature(ladder):
    return [(r.key, r.quote.id if r.quote else None, round(r.amount, 2), r.start) for r in ladder.rungs]


def today_actions(ladder, today):
    """What the plan says to buy now (not yet held): [(goal, type label, product, amount, maturity)]."""
    out = []
    for plan in ladder.reserves + ladder.goals:
        for r in plan.rungs:
            if r.held or r.quote is None or r.start > today or r.tranche.kind == "reinvest":
                continue
            out.append({"goal": plan.goal.name, "type": opt.TYPE_LABELS[r.quote.type], "label": r.option.label,
                        "amount": r.amount, "maturity": r.maturity, "fixed": r.quote.type in FIXED_TYPES})
    return out


def profile_of(plan):
    """Per goal: share of new money in fixed-rate products, average fixed term (years), first lock-in date."""
    invested = [r for r in plan.rungs if r.tranche.kind not in ("reinvest", "held") and r.quote is not None]
    total = sum(r.amount for r in invested)
    fixed = [r for r in plan.rungs if not r.held and r.quote is not None and r.quote.type in FIXED_TYPES and r.maturity]
    share = sum(r.amount for r in invested if r.quote.type in FIXED_TYPES) / total if total else 0.0
    weight = sum(r.amount for r in fixed)
    term = sum(r.amount * val.years(r.start, r.maturity) for r in fixed) / weight if weight else 0.0
    return {"fixed_share": share, "avg_term": term, "first_lock": min((r.start for r in fixed), default=None),
            "types": sorted({opt.TYPE_LABELS[r.quote.type] for r in plan.rungs if r.quote is not None and not r.held},
                            key=english)}


def goal_changes(current, recommended):
    """Per goal: the strategy profile in both plans and a short explanation ([] if nothing differs)."""
    rec = {p.key: p for p in recommended.reserves + recommended.goals}
    out = []
    for p in current.reserves + current.goals:
        q = rec.get(p.key)
        if q is None:
            continue
        a, b = profile_of(p), profile_of(q)
        lines = []
        if abs(a["fixed_share"] - b["fixed_share"]) >= 0.05:
            lines.append(T("fixed-rate share %(a)s → %(b)s", a=f"{a['fixed_share']:.0%}", b=f"{b['fixed_share']:.0%}"))
        if abs(a["avg_term"] - b["avg_term"]) >= 0.1:
            lines.append(T("average fixed term %(a)s → %(b)s years", a=f"{a['avg_term']:.1f}", b=f"{b['avg_term']:.1f}"))
        if a["first_lock"] != b["first_lock"] and (a["first_lock"] or b["first_lock"]):
            fmt = lambda d: f"{d:%b %Y}" if d else T("none")
            lines.append(T("first lock-in %(a)s → %(b)s", a=fmt(a["first_lock"]), b=fmt(b["first_lock"])))
        if [code_of(t) for t in a["types"]] != [code_of(t) for t in b["types"]]:
            lines.append(T("products %(a)s → %(b)s", a=join_lazy(", ", a["types"]) if a["types"] else "–",
                           b=join_lazy(", ", b["types"]) if b["types"] else "–"))
        out.append({"goal": p.goal.name, "current": a, "recommended": b, "changes": lines})
    return out


# --- the plan's own assumption ----------------------------------------------------------------------

def base_short_change_bp(base_model, d):
    """How much the plan's own assumption already moves the short rate (1 month) by date d, in bp."""
    t0 = base_model.today
    return (base_model.rate_at(d, curves.ONE_MONTH) - base_model.rate_at(t0, curves.ONE_MONTH)) * 100


# --- the rate path chart: data for static/js/rate_path.js and the server-drawn fallback -------------

CHART = {"w": 760, "h": 300, "left": 56, "right": 16, "top": 16, "bottom": 34}
CHART_MONTHS = 48


def chart_data(base_model, data, today, months=CHART_MONTHS):
    """Everything the editable chart needs. y = change of the short-term rate (overnight) against today, in bp:
    the plan's assumption (base), the user's moves on top (editable) and fixed curve changes."""
    end = val.add_months(today, months)
    base = [(val.add_months(today, k), base_short_change_bp(base_model, val.add_months(today, k)))
            for k in range(months + 1)]
    moves, fixed = [], []
    for e in (data or {}).get("events", []):
        d = date.fromisoformat(e["date"])
        if d <= today:
            continue
        if e.get("shape") == curves.CURVE:
            ev = curves.RateEvent(d, curves.CURVE, 0, tuple((float(t), float(b)) for t, b in e.get("deltas", ())))
            fixed.append({"date": d.isoformat(), "bp": round(ev.delta(0) * 1e4, 1)})
        else:
            moves.append({"date": d.isoformat(), "bp": float(e.get("bp") or 0), "shape": e.get("shape", curves.POLICY)})
    return {"today": today.isoformat(), "end": end.isoformat(), "maxMoves": MAX_EVENTS, "geom": CHART,
            "base": [[d.isoformat(), round(b, 1)] for d, b in base], "moves": moves, "fixed": fixed}


def static_chart(cd):
    """Server-drawn version of the chart (without JavaScript): same scales as rate_path.js."""
    g = cd["geom"]
    t0, t1 = date.fromisoformat(cd["today"]), date.fromisoformat(cd["end"])
    steps = sorted([(date.fromisoformat(m["date"]), m["bp"]) for m in cd["moves"]]
                   + [(date.fromisoformat(f["date"]), f["bp"]) for f in cd["fixed"]])

    def overlay(d):
        return sum(b for when, b in steps if when <= d)

    base = [(date.fromisoformat(d), b) for d, b in cd["base"]]
    scen = [(d, b + overlay(d)) for d, b in base]
    # add the step corners on the move dates
    corners = sorted(set(d for d, _ in base) | set(d for d, _ in steps if t0 < d <= t1))
    base_at = lambda d: next((b for x, b in reversed(base) if x <= d), base[0][1])
    scen = [(d, base_at(d) + overlay(d)) for d in corners]
    values = [b for _, b in scen + base] + [0]
    lo, hi = min(values) - 15, max(values) + 15
    lo, hi = 25 * (lo // 25), 25 * (-(-hi // 25))
    span = (t1 - t0).days or 1
    px = lambda d: g["left"] + (d - t0).days / span * (g["w"] - g["left"] - g["right"])
    py = lambda b: g["top"] + (hi - b) / (hi - lo) * (g["h"] - g["top"] - g["bottom"])

    def stepline(points):
        out, prev = [], None
        for d, b in points:
            if prev is not None:
                out.append(f"{px(d):.1f},{py(prev):.1f}")
            out.append(f"{px(d):.1f},{py(b):.1f}")
            prev = b
        return " ".join(out)

    ticks = []
    step = 25 if hi - lo <= 200 else 50
    v = step * -(-lo // step)
    while v <= hi:
        ticks.append({"label": "0" if v == 0 else f"{'+' if v > 0 else '−'}{abs(int(v))} bp", "y": round(py(v), 1),
                      "zero": v == 0})
        v += step
    years = [{"label": f"{val.add_months(t0, m):%b %Y}", "x": round(px(val.add_months(t0, m)), 1),
              "anchor": "start" if m == 0 else "end" if m == CHART_MONTHS else "middle"}
             for m in range(0, CHART_MONTHS + 1, 12)]
    handles = [{"x": round(px(d), 1), "y": round(py(base_at(d) + overlay(d)), 1), "bp": b, "date": d}
               for d, b in sorted((date.fromisoformat(m["date"]), m["bp"]) for m in cd["moves"])]
    return {**g, "plot_right": g["w"] - g["right"], "plot_bottom": g["h"] - g["bottom"], "ticks": ticks,
            "years": years, "base": stepline(base), "scenario": stepline(scen), "handles": handles}


# --- building blocks: how the plan changes, product by product -------------------------------------

def _block_label(q, o):
    if q.type == FIXED_DEPOSIT:
        return T("Fixed deposit %(months)s m · %(account)s", months=str(q.term_months), account=q.account)
    if q.type == BUND:
        return T("Bund %(month)s", month=f"{q.maturity:%b %Y}")
    if q.type == TM_ETF:
        return T("ETF %(year)s · %(issuer)s", year=f"{q.maturity:%Y}", issuer=q.issuer)
    if q.type == MM_ETF:
        return T("Money-market ETF · %(provider)s", provider=o.broker.name if o.broker else q.issuer)
    return T("Call money · %(provider)s", provider=o.broker.name if o.broker else q.account)


def _blocks_of(plan, today):
    """Rungs merged per product (and broker): one block per product the goal uses."""
    groups = {}
    for r in plan.rungs:
        q = r.quote
        if q is None:
            continue
        key = (q.id, r.option.broker.name if r.option.broker else "")
        g = groups.setdefault(key, {"key": key, "type": q.type, "type_label": opt.TYPE_LABELS[q.type],
                                    "label": _block_label(q, r.option), "amount": 0.0, "from_payouts": 0.0,
                                    "start": r.start, "end": r.maturity or r.end, "n": 0, "today": False,
                                    "held": False, "planned": True, "rates": []})
        if r.tranche.kind == "reinvest":
            g["from_payouts"] += r.amount
        else:
            g["amount"] += r.amount
            g["n"] += 1
        g["start"] = min(g["start"], r.start)
        g["end"] = max(g["end"], r.maturity or r.end)
        g["today"] |= r.start <= today and not r.held
        g["held"] |= r.held
        g["planned"] &= r.status == "planned"
        g["rates"].append(r.rate_pa)
    for g in groups.values():
        g["rate_lo"], g["rate_hi"] = min(g["rates"]), max(g["rates"])
        g["total"] = g["amount"] + g["from_payouts"]
    return groups


def _pack(blocks):
    """Assign rows so blocks that overlap in time don't share a row."""
    rows = []
    for b in sorted(blocks, key=lambda b: (b["start"], b["end"])):
        for i, last_end in enumerate(rows):
            if b["start"] >= last_end:
                b["row"], rows[i] = i, b["end"]
                break
        else:
            b["row"] = len(rows)
            rows.append(b["end"])
    return len(rows)


def building_blocks(current, recommended, today):
    """Per goal: the products of the current plan and of the plan for the scenario, each marked kept / changed /
    out / in, positioned on a shared time axis (percent). Goals without a difference are flagged `same`."""
    cur_plans = current.reserves + current.goals
    rec_by_key = {p.key: p for p in recommended.reserves + recommended.goals}
    horizon = max([p.due for p in cur_plans if p.goal.earliest_date] + [val.add_months(today, 12)]
                  + [r.maturity or r.end for p in cur_plans + list(rec_by_key.values()) for r in p.rungs])
    span = max(1, (horizon - today).days)
    pos = lambda d: max(0.0, min(100.0, (d - today).days / span * 100))
    out = []
    for p in cur_plans:
        q = rec_by_key.get(p.key)
        if q is None:
            continue
        a, b = _blocks_of(p, today), _blocks_of(q, today)
        changes = {"in": 0, "out": 0, "changed": 0}
        for key, blk in a.items():
            other = b.get(key)
            if other is None:
                blk["status"] = "out"
                changes["out"] += 1
            elif abs(other["total"] - blk["total"]) > max(10.0, 0.02 * blk["total"]) or \
                    (other["start"].year, other["start"].month) != (blk["start"].year, blk["start"].month):
                blk["status"] = other["status"] = "changed"
                blk["other"], other["other"] = other, blk
                changes["changed"] += 1
            else:
                blk["status"] = other["status"] = "kept"
        for key, blk in b.items():
            if key not in a:
                blk["status"] = "in"
                changes["in"] += 1
        lanes = []
        for name, blocks in (("current", list(a.values())), ("scenario", list(b.values()))):
            rows = _pack(blocks)
            for blk in blocks:
                blk["left"] = round(pos(blk["start"]), 2)
                blk["width"] = round(max(1.2, pos(blk["end"]) - pos(blk["start"])), 2)
            lanes.append({"name": name, "rows": max(1, rows), "blocks": sorted(blocks, key=lambda x: (x["row"], x["start"]))})
        due = p.goal.earliest_date
        out.append({"goal": p.goal.name, "key": p.key, "is_reserve": p.is_reserve, "due": due,
                    "due_pos": round(pos(due), 2) if due else None, "lanes": lanes, "changes": changes,
                    "same": not any(changes.values()),
                    "out": [x for x in a.values() if x["status"] == "out"],
                    "in": [x for x in b.values() if x["status"] == "in"],
                    "changed": [x for x in a.values() if x["status"] == "changed"],
                    "kept": [x for x in a.values() if x["status"] == "kept"]})
    ticks = []
    d = date(today.year + 1, 1, 1)
    while d < horizon:
        ticks.append({"label": d.year, "pos": round(pos(d), 2)})
        d = date(d.year + 1, 1, 1)
    return {"goals": out, "ticks": ticks, "horizon": horizon}


def today_diff(current, recommended, today):
    """What changes in today's purchases: [{status: out|in|changed|kept, label, type, goal, amount, other}]."""
    def keyed(ladder):
        out = {}
        for a in today_actions(ladder, today):
            k = (a["goal"], english(a["label"]))
            if k in out:
                out[k]["amount"] += a["amount"]
            else:
                out[k] = dict(a)
        return out
    a, b = keyed(current), keyed(recommended)
    rows = []
    for k, x in a.items():
        y = b.get(k)
        if y is None:
            rows.append({**x, "status": "out"})
        elif abs(y["amount"] - x["amount"]) > max(10.0, 0.02 * x["amount"]):
            rows.append({**x, "status": "changed", "other": y["amount"]})
        else:
            rows.append({**x, "status": "kept"})
    rows += [{**y, "status": "in"} for k, y in b.items() if k not in a]
    order = {"out": 0, "in": 1, "changed": 2, "kept": 3}
    return sorted(rows, key=lambda r: (order[r["status"]], r["goal"], english(r["label"])))
