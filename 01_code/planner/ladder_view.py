"""Turns optimizer results into plain data for the ladder page: the per-goal flow chart (JSON for
static/js/ladder_flow.js) with the terms, alternatives and broker comparison of every rung."""
from django.urls import reverse

from core.texts import T
from planner.optimizer import CURRENT_ACCOUNT_LABEL, TYPE_LABELS, insurance_text, planned_basis, quote_name

PAYOUTS = {0: T("at maturity"), 1: T("yearly"), 2: T("twice a year"), 4: T("quarterly"), 12: T("monthly")}
TAX_TEXT = {"yes": T("deducted automatically (exemption order possible)"),
            "no": T("not deducted: declare in your tax return"), "unknown": T("unknown: assume tax return needed")}


def eur(x):
    return f"€{x:,.2f}"


def _months_between(a, b):
    return max(0, (b.year - a.year) * 12 + b.month - a.month)


def _key_terms(rung, mode="constant"):
    """The three figures shown first: who, which rate, how long. [(label, value, note)]."""
    q, o = rung.quote, rung.option
    if rung.held:
        basis = T("your purchase")
    elif not rung.firm:
        basis = T("planned, %(basis)s", basis=planned_basis(mode))
    else:
        basis = T("today's quote")
    if q is None:
        return [(T("Provider"), CURRENT_ACCOUNT_LABEL, ""), (T("Interest rate"), "0 %", ""),
                (T("Term & maturity"), T("daily access"), "")]
    via = o.broker.name if o.broker else (q.account if q.account != q.issuer else "")
    issuer = (T("Issuer"), q.issuer, T("via %(provider)s", provider=via) if via else "")
    if q.type == "call_money":
        variable = T("variable, follows €STR") if mode == "forward" else T("variable")
        rate = (T("Interest rate"), T("%(rate)s %% p.a.", rate=f"{q.yield_pa:.2f}"),
                o.valuation.notes[0] if o.valuation.notes else variable)
        term = (T("Term & maturity"), T("daily access"), T("no fixed term"))
    elif q.type == "fixed_deposit":
        y = o.valuation.yield_used if o.valuation.yield_used is not None else q.yield_pa
        rate = (T("Interest rate"), T("%(rate)s %% p.a.", rate=f"{y:.2f}"), T("fixed for the term") if rung.firm
                else T("%(basis)s; today %(rate)s %%", basis=basis, rate=f"{q.yield_pa:.2f}"))
        term = (T("Term & maturity"), T("%(n)s months", n=str(q.term_months)),
                T("matures %(date)s", date=f"{rung.maturity:%d %b %Y}"))
    elif q.type in ("bund", "tm_etf"):
        y = o.valuation.yield_used if o.valuation.yield_used is not None else q.yield_pa
        note = basis
        if q.type == "tm_etf":
            note = T("%(basis)s; before %(ter)s %% TER", basis=basis, ter=f"{q.ter_pa:.2f}")
        rate = (T("Yield to maturity"), T("%(rate)s %% p.a.", rate=f"{y:.2f}"), note)
        term = (T("Term & maturity"), T("matures %(date)s", date=f"{q.maturity:%d %b %Y}"),
                T("in %(n)s months", n=str(_months_between(rung.start, q.maturity))))
    else:  # money-market ETF
        y = (o.valuation.yield_used or 0.0) - q.ter_pa
        rate = (T("Return (indicative)"), T("%(rate)s %% p.a.", rate=f"{y:.2f}"), T("≈ €STR − TER, variable"))
        term = (T("Term & maturity"), T("daily access"), T("sale settles in 2 business days"))
    return [issuer, rate, term]


def _plan_terms(rung):
    """The second row of key figures: how much, when, and where it is bought. [(label, value, note)]."""
    t, o = rung.tranche, rung.option
    source = {"capital": T("from money available now"), "savings": T("from monthly savings"),
              "reinvest": T("re-invested payout")}.get(t.kind, t.label)
    amount = (T("Invested"), eur(rung.amount), source)
    when = (T("Investment date"), f"{rung.start:%d %b %Y}",
            T("already bought") if rung.held else T("buy now") if rung.firm else T("planned, not locked"))
    if rung.quote is None:
        return [amount, when, (T("Platform"), T("Your current account"), "")]
    q = rung.quote
    if o.broker:
        note = T("broker, new account needed") if o.new_account else T("broker, you have this account")
    elif o.account != q.issuer:
        note = (T("deposit platform for %(issuer)s, new account needed", issuer=q.issuer) if o.new_account
                else T("deposit platform for %(issuer)s, you have this account", issuer=q.issuer))
    else:
        note = (T("directly at the bank, new account needed") if o.new_account
                else T("directly at the bank, you have this account"))
    return [amount, when, (T("Platform"), o.account, note)]


def _terms(rung, plan, mode="constant"):
    """Everything below the key figures (shown under "More details")."""
    q, o = rung.quote, rung.option
    if rung.held:
        status = T("Held: you bought this on %(date)s", date=f"{rung.start:%d %b %Y}")
    elif rung.firm:
        status = T("Firm: bought today at today's terms")
    else:
        status = T("Planned for %(month)s %(basis)s (not locked)", month=f"{rung.start:%d %b %Y}",
                   basis=planned_basis(mode))
    rows = [(T("Status"), status)]
    if q is None:
        return rows
    rows.append((T("Product"), quote_name(q)))
    if q.isin:
        rows.append(("ISIN", q.isin))
    if o.broker and not o.broker.verified:
        rows.append((T("Broker conditions"), T("not verified")))
    if q.type in ("fixed_deposit", "call_money"):
        basis = T("nominal") if q.rate_basis == "nominal" else T("effective")
        rows.append((T("Rate basis"), T("%(basis)s, %(day_count)s", basis=basis, day_count=q.day_count)))
        payout = PAYOUTS.get(q.payouts_per_year) or T("%(n)s× a year", n=str(q.payouts_per_year))
        rows.append((T("Interest paid"), T("%(payout)s, compounded", payout=payout) if q.accumulating
                     else T("%(payout)s, paid out", payout=payout)))
        rows.append((T("Minimum / maximum"), T("%(min)s / %(max)s", min=eur(q.min_amount),
                                                max=eur(q.max_amount) if q.max_amount else T("none"))))
        rows.append((T("Deposit insurance"), insurance_text(q) or T(
            "%(country)s: statutory, up to €%(limit)s per bank", country=q.country,
            limit=f"{int(q.insurance_limit or 100000):,}")))
        if q.rating:
            rows.append((T("Country rating (S&P)"), q.rating))
        rows.append((T("Early exit"), T("daily access") if q.type == "call_money"
                     else T("usually not possible before maturity")))
        if q.type == "call_money":
            rows += [(T("Rate assumption"), note) for note in o.valuation.notes]
    elif q.type == "bund":
        rows += [(T("Coupon"), T("%(rate)s %% yearly", rate=f"{q.coupon_pa:.2f}")),
                 (T("Redemption"), T("at 100 %% on the maturity date")),
                 (T("Price paid"), T("%(price)s %% clean + accrued interest (T+2)",
                                     price=f"{getattr(o.valuation, 'clean_price', q.price or 0):.3f}"))]
    elif q.type == "tm_etf":
        rows.append((T("At fund maturity"), T("pays out, then the fund closes")))
        if q.yield_as_of:
            rows.append((T("Yield as of"), T("%(date)s (issuer)", date=f"{q.yield_as_of:%d %b %Y}")))
        rows += [(T("Running costs (TER)"), T("%(rate)s %% p.a.", rate=f"{q.ter_pa:.2f}")),
                 (T("Share class"), T("accumulating") if q.accumulating else T("distributing"))]
        if q.avg_rating:
            rows.append((T("Average rating"), q.avg_rating))
        rows += [(T("Model"), note) for note in o.valuation.notes]
    elif q.type == "mm_etf":
        rows += [(T("Return basis"), T("€STR − TER (indicative)")),
                 (T("Running costs (TER)"), T("%(rate)s %% p.a.", rate=f"{q.ter_pa:.2f}")),
                 (T("Replication"), q.replication or "–")]
    rows.append((T("Tax"), TAX_TEXT.get(q.tax_auto if not q.is_security else "yes")))
    if o.valuation.fees:
        rows.append((T("Fees and spreads"), eur(o.valuation.fees)))
    if rung.reinvested_into is None:
        rows.append((T("Value on goal date"), eur(rung.end_value)))
    elif rung.parked_after:
        rows.append((T("Pays out"), T("%(amount)s on %(date)s, then parked in call money", amount=eur(rung.end_value),
                                      date=f"{rung.end:%d %b %Y}")))
    else:
        rows.append((T("Pays out"), T("%(amount)s on %(date)s, then re-invested", amount=eur(rung.end_value),
                                      date=f"{rung.end:%d %b %Y}")))
    rows.append((T("Rate over the period"), T("%(rate)s %% p.a. after fees", rate=f"{rung.rate_pa:.2f}")))
    if rung.break_even is not None:
        rows.append((T("Break-even"), T("Call money would have to average at least %(rate)s %% p.a. until %(date)s "
                                        "to beat this", rate=f"{rung.break_even:.2f}", date=f"{rung.end:%d %b %Y}")))
    if rung.risk:
        r = rung.risk
        if r["held"]:
            rows.append((T("Price risk"), T("€0 if held to maturity; selling early (%(date)s) after +1 pp: %(loss1)s, "
                                            "+2 pp: %(loss2)s", date=f"{r['sale_date']:%b %Y}",
                                            loss1=eur(r["shock_1"]), loss2=eur(r["shock_2"]))))
        else:
            rows.append((T("Price risk if sold early"), T("%(date)s: rates +1 pp %(loss1)s, +2 pp %(loss2)s",
                                                          date=f"{r['sale_date']:%b %Y}", loss1=eur(r["shock_1"]),
                                                          loss2=eur(r["shock_2"]))))
    if rung.tax:
        rows.append((T("Estimated tax"), eur(rung.tax)))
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
            label = {"capital": T("Money available now"), "savings": T("Monthly savings")}.get(r.tranche.kind,
                                                                                               r.tranche.label)
            if r.tranche.kind == "income" and not r.tranche.certain:
                label = T("%(label)s (uncertain)", label=label)
            src = sources.setdefault(sid, {"id": sid, "label": label, "amount": 0.0, "kind": r.tranche.kind})
            src["amount"] += r.amount
        q = r.quote
        end = r.maturity if r.maturity and r.maturity < r.end else r.end
        rungs.append({
            "id": r.key, "type": q.type if q else "current", "typeLabel": TYPE_LABELS[q.type if q else None],
            "provider": r.option.provider_label, "product": quote_name(q) if q else CURRENT_ACCOUNT_LABEL,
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
