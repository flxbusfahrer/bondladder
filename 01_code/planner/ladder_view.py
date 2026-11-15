"""Turns optimizer results into plain data for the ladder page: the per-goal flow chart (JSON for
static/js/ladder_flow.js) with the terms, alternatives and broker comparison of every rung."""
from django.urls import reverse

from planner.optimizer import TYPE_LABELS, planned_basis

PAYOUTS = {0: "at maturity", 1: "yearly", 2: "twice a year", 4: "quarterly", 12: "monthly"}
TAX_TEXT = {"yes": "deducted automatically (exemption order possible)", "no": "not deducted: declare in your tax return",
            "unknown": "unknown: assume tax return needed"}


def eur(x):
    return f"€{x:,.2f}"


def _months_between(a, b):
    return max(0, (b.year - a.year) * 12 + b.month - a.month)


def _key_terms(rung, mode="constant"):
    """The three figures shown first: who, which rate, how long. [(label, value, note)]."""
    q, o = rung.quote, rung.option
    basis = "your purchase" if rung.held else "planned, " + planned_basis(mode) if not rung.firm else "today's quote"
    if q is None:
        return [("Provider", "Current account", ""), ("Interest rate", "0 %", ""),
                ("Term & maturity", "daily access", "")]
    via = o.broker.name if o.broker else (q.account if q.account != q.issuer else "")
    issuer = ("Issuer", q.issuer, f"via {via}" if via else "")
    if q.type == "call_money":
        rate = ("Interest rate", f"{q.yield_pa:.2f} % p.a.",
                o.valuation.notes[0] if o.valuation.notes else "variable" + (", follows €STR" if mode == "forward" else ""))
        term = ("Term & maturity", "daily access", "no fixed term")
    elif q.type == "fixed_deposit":
        y = o.valuation.yield_used if o.valuation.yield_used is not None else q.yield_pa
        rate = ("Interest rate", f"{y:.2f} % p.a.", "fixed for the term" if rung.firm
                else f"{basis}; today {q.yield_pa:.2f} %")
        term = ("Term & maturity", f"{q.term_months} months", f"matures {rung.maturity:%d %b %Y}")
    elif q.type in ("bund", "tm_etf"):
        y = o.valuation.yield_used if o.valuation.yield_used is not None else q.yield_pa
        note = basis
        if q.type == "tm_etf":
            note += f"; before {q.ter_pa:.2f} % TER"
        rate = ("Yield to maturity", f"{y:.2f} % p.a.", note)
        term = ("Term & maturity", f"matures {q.maturity:%d %b %Y}",
                f"in {_months_between(rung.start, q.maturity)} months")
    else:  # money-market ETF
        y = (o.valuation.yield_used or 0.0) - q.ter_pa
        rate = ("Return (indicative)", f"{y:.2f} % p.a.", "≈ €STR − TER, variable")
        term = ("Term & maturity", "daily access", "sale settles in 2 business days")
    return [issuer, rate, term]


def _plan_terms(rung):
    """The second row of key figures: how much, when, and where it is bought. [(label, value, note)]."""
    t, o = rung.tranche, rung.option
    source = {"capital": "from money available now", "savings": "from monthly savings",
              "reinvest": "re-invested payout"}.get(t.kind, t.label)
    amount = ("Invested", eur(rung.amount), source)
    when = ("Investment date", f"{rung.start:%d %b %Y}",
            "already bought" if rung.held else "buy now" if rung.firm else "planned, not locked")
    if rung.quote is None:
        return [amount, when, ("Platform", "Your current account", "")]
    q = rung.quote
    if o.broker:
        note = "broker"
    elif o.account != q.issuer:
        note = f"deposit platform for {q.issuer}"
    else:
        note = "directly at the bank"
    note += ", new account needed" if o.new_account else ", you have this account"
    return [amount, when, ("Platform", o.account, note)]


def _terms(rung, plan, mode="constant"):
    """Everything below the key figures (shown under "More details")."""
    q, o = rung.quote, rung.option
    rows = [("Status", f"Held: you bought this on {rung.start:%d %b %Y}" if rung.held
             else "Firm: bought today at today's terms" if rung.firm
             else f"Planned for {rung.start:%d %b %Y} {planned_basis(mode)} (not locked)")]
    if q is None:
        return rows
    rows.append(("Product", q.name))
    if q.isin:
        rows.append(("ISIN", q.isin))
    if o.broker and not o.broker.verified:
        rows.append(("Broker conditions", "not verified"))
    if q.type in ("fixed_deposit", "call_money"):
        basis = "nominal" if q.rate_basis == "nominal" else "effective"
        rows.append(("Rate basis", f"{basis}, {q.day_count}"))
        rows.append(("Interest paid", PAYOUTS.get(q.payouts_per_year, f"{q.payouts_per_year}× a year")
                     + (", compounded" if q.accumulating else ", paid out")))
        rows.append(("Minimum / maximum", f"{eur(q.min_amount)} / " + (eur(q.max_amount) if q.max_amount else "none")))
        rows.append(("Deposit insurance", q.insurance_note or f"{q.country}: statutory, up to €{int(q.insurance_limit or 100000):,} per bank"))
        if q.rating:
            rows.append(("Country rating (S&P)", q.rating))
        rows.append(("Early exit", "daily access" if q.type == "call_money" else "usually not possible before maturity"))
        if q.type == "call_money":
            rows += [("Rate assumption", note) for note in o.valuation.notes]
    elif q.type == "bund":
        rows += [("Coupon", f"{q.coupon_pa:.2f} % yearly"), ("Redemption", "at 100 % on the maturity date"),
                 ("Price paid", f"{getattr(o.valuation, 'clean_price', q.price or 0):.3f} % clean + accrued interest (T+2)")]
    elif q.type == "tm_etf":
        rows.append(("At fund maturity", "pays out, then the fund closes"))
        if q.yield_as_of:
            rows.append(("Yield as of", f"{q.yield_as_of:%d %b %Y} (issuer)"))
        rows += [("Running costs (TER)", f"{q.ter_pa:.2f} % p.a."), ("Share class", "accumulating" if q.accumulating else "distributing")]
        if q.avg_rating:
            rows.append(("Average rating", q.avg_rating))
        rows += [("Model", note) for note in o.valuation.notes]
    elif q.type == "mm_etf":
        rows += [("Return basis", "€STR − TER (indicative)"), ("Running costs (TER)", f"{q.ter_pa:.2f} % p.a."),
                 ("Replication", q.replication or "–")]
    rows.append(("Tax", TAX_TEXT.get(q.tax_auto if not q.is_security else "yes")))
    if o.valuation.fees:
        rows.append(("Fees and spreads", eur(o.valuation.fees)))
    rows += [("Value on goal date" if rung.reinvested_into is None else "Pays out", eur(rung.end_value)
              + (f" on {rung.end:%d %b %Y}, then {'parked in call money' if rung.parked_after else 're-invested'}"
                 if rung.reinvested_into else "")),
             ("Rate over the period", f"{rung.rate_pa:.2f} % p.a. after fees")]
    if rung.break_even is not None:
        rows.append(("Break-even", f"Call money would have to average at least {rung.break_even:.2f} % p.a. "
                                   f"until {rung.end:%d %b %Y} to beat this"))
    if rung.risk:
        r = rung.risk
        if r["held"]:
            rows.append(("Price risk", f"€0 if held to maturity; selling early ({r['sale_date']:%b %Y}) after +1 pp: "
                                       f"{eur(r['shock_1'])}, +2 pp: {eur(r['shock_2'])}"))
        else:
            rows.append(("Price risk if sold early", f"{r['sale_date']:%b %Y}: rates +1 pp {eur(r['shock_1'])}, "
                                                     f"+2 pp {eur(r['shock_2'])}"))
    if rung.tax:
        rows.append(("Estimated tax", eur(rung.tax)))
    return rows


def _source_id(rung):
    t = rung.tranche
    if t.kind == "reinvest":
        return None
    return "income-" + t.id if t.kind == "income" else t.kind


def goal_flow(plan, today, mode="constant"):
    sources, rungs = {}, []
    for r in plan.rungs:
        sid = _source_id(r)
        if sid:
            label = {"capital": "Money available now", "savings": "Monthly savings"}.get(r.tranche.kind, r.tranche.label)
            if r.tranche.kind == "income" and not r.tranche.certain:
                label += " (uncertain)"
            src = sources.setdefault(sid, {"id": sid, "label": label, "amount": 0.0, "kind": r.tranche.kind})
            src["amount"] += r.amount
        q = r.quote
        end = r.maturity if r.maturity and r.maturity < r.end else r.end
        rungs.append({
            "id": r.key, "type": q.type if q else "current", "typeLabel": TYPE_LABELS[q.type if q else None],
            "provider": r.option.provider, "product": q.name if q else "Current account",
            "start": r.start.isoformat(), "end": end.isoformat(), "release": r.end.isoformat(),
            "amount": round(r.amount, 2), "value": round(r.end_value, 2), "status": r.status,
            "source": sid, "parent": r.tranche.parent, "child": r.reinvested_into, "parkedAfter": r.parked_after,
            "rate": round(r.rate_pa, 2), "keyTerms": _key_terms(r, mode), "planTerms": _plan_terms(r), "terms": _terms(r, plan, mode), "badges": r.badges, "why": r.why,
            "considered": r.considered,
            # "I did this": record a fixed-term purchase that is due now (planner.tracking).
            "doneUrl": reverse("track:holding_new") + "?rung=" + r.key
            if r.status == "firm" and q is not None and q.type in ("fixed_deposit", "bund", "tm_etf")
            and r.tranche.kind != "reinvest" else None,
            "alternatives": [{
                "label": a.label, "type": a.type, "provider": a.provider, "rate": round(a.rate_pa, 2),
                "value": round(a.end_value, 2), "afterTax": round(a.after_tax, 2), "diff": round(a.difference, 2),
                "needed": round(a.amount_needed, 2), "reason": a.reason, "equal": a.practically_equal,
                "newAccount": a.new_account, "bestOfType": a.best_of_type,
            } for a in r.alternatives],
            "brokers": [[name, fee, value, existing, note] for name, fee, value, existing, note in r.broker_costs],
        })
    dated = plan.goal.earliest_date is not None
    return {
        "key": plan.key, "name": plan.goal.name, "amount": float(plan.goal.amount), "dated": dated, "rateMode": mode,
        "due": plan.due.isoformat(), "today": today.isoformat(), "reserve": plan.is_reserve,
        "value": round(plan.value, 2), "afterTax": round(plan.after_tax, 2), "onTrack": plan.on_track,
        "sources": list(sources.values()), "rungs": rungs,
    }
