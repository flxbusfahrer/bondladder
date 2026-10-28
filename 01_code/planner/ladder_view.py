"""Turns optimizer results into plain data for the ladder page: the per-goal flow chart (JSON for
static/js/ladder_flow.js) with the terms, alternatives and broker comparison of every rung."""
from planner.optimizer import TYPE_LABELS

PAYOUTS = {0: "at maturity", 1: "yearly", 2: "twice a year", 4: "quarterly", 12: "monthly"}
TAX_TEXT = {"yes": "deducted automatically (exemption order possible)", "no": "not deducted: declare in your tax return",
            "unknown": "unknown: assume tax return needed"}


def eur(x):
    return f"€{x:,.2f}"


def _terms(rung, plan):
    q, o = rung.quote, rung.option
    rows = [("Status", "Firm: bought today at today's terms" if rung.firm
             else f"Planned for {rung.start:%d %b %Y} at today's rates (not locked)")]
    if q is None:
        return rows + [("Interest", "0 % (current account)")]
    rows += [("Product", q.name), ("Issuer", q.issuer)]
    if o.broker:
        rows.append(("Bought via", o.broker.name + ("" if o.broker.verified else " (conditions not verified)")))
    elif q.account != q.issuer:
        rows.append(("Platform", q.account))
    if q.isin:
        rows.append(("ISIN", q.isin))
    if q.type in ("fixed_deposit", "call_money"):
        basis = "nominal" if q.rate_basis == "nominal" else "effective"
        rows.append(("Rate", f"{q.yield_pa:.2f} % p.a. ({basis}, {q.day_count})"
                     + (" – assumed constant" if q.type == "call_money" else "")))
        rows.append(("Interest paid", PAYOUTS.get(q.payouts_per_year, f"{q.payouts_per_year}× a year")
                     + (", compounded" if q.accumulating else ", paid out")))
        if q.term_months:
            rows.append(("Term", f"{q.term_months} months, matures {rung.maturity:%d %b %Y}"))
        rows.append(("Minimum / maximum", f"{eur(q.min_amount)} / " + (eur(q.max_amount) if q.max_amount else "none")))
        rows.append(("Deposit insurance", q.insurance_note or f"{q.country}: statutory, up to €{int(q.insurance_limit or 100000):,} per bank"))
        if q.rating:
            rows.append(("Country rating (S&P)", q.rating))
        rows.append(("Early exit", "daily access" if q.type == "call_money" else "usually not possible before maturity"))
    elif q.type == "bund":
        rows += [("Coupon", f"{q.coupon_pa:.2f} % yearly"), ("Matures", f"{q.maturity:%d %b %Y} at 100 %"),
                 ("Yield used", f"{o.valuation.yield_used:.3f} %" + (" (today's quote)" if rung.firm else " (static curve)")),
                 ("Price paid", f"{getattr(o.valuation, 'clean_price', q.price or 0):.3f} % clean + accrued interest (T+2)")]
    elif q.type == "tm_etf":
        rows += [("Fund matures", f"{q.maturity:%d %b %Y} (pays out, then the fund closes)"),
                 ("Yield to maturity", f"{o.valuation.yield_used:.2f} % (issuer, as of {q.yield_as_of:%d %b %Y})" if q.yield_as_of
                  else f"{o.valuation.yield_used:.2f} %"),
                 ("Running costs (TER)", f"{q.ter_pa:.2f} % p.a."), ("Share class", "accumulating" if q.accumulating else "distributing")]
        if q.avg_rating:
            rows.append(("Average rating", q.avg_rating))
        rows += [("Model", note) for note in o.valuation.notes]
    elif q.type == "mm_etf":
        rows += [("Return basis", "€STR − TER (indicative)"), ("Running costs (TER)", f"{q.ter_pa:.2f} % p.a."),
                 ("Replication", q.replication or "–"), ("Selling", "settles in 2 business days (T+2)")]
    rows.append(("Tax", TAX_TEXT.get(q.tax_auto if not q.is_security else "yes")))
    if o.valuation.fees:
        rows.append(("Fees and spreads", eur(o.valuation.fees)))
    rows += [("Invested", eur(rung.amount)),
             ("Value on goal date" if rung.reinvested_into is None else "Pays out", eur(rung.end_value)
              + (f" on {rung.end:%d %b %Y}, then re-invested" if rung.reinvested_into else "")),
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


def goal_flow(plan, today):
    sources, rungs = {}, []
    for r in plan.rungs:
        sid = _source_id(r)
        if sid:
            label = {"capital": "Starting capital", "savings": "Monthly savings"}.get(r.tranche.kind, r.tranche.label)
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
            "source": sid, "parent": r.tranche.parent, "child": r.reinvested_into,
            "rate": round(r.rate_pa, 2), "terms": _terms(r, plan), "badges": r.badges, "why": r.why,
            "considered": r.considered,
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
        "key": plan.key, "name": plan.goal.name, "amount": float(plan.goal.amount), "dated": dated,
        "due": plan.due.isoformat(), "today": today.isoformat(), "reserve": plan.is_reserve,
        "value": round(plan.value, 2), "afterTax": round(plan.after_tax, 2), "onTrack": plan.on_track,
        "sources": list(sources.values()), "rungs": rungs,
    }
