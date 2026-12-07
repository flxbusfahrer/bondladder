"""Django glue for the optimizer: snapshot → engine inputs → ladder → affiliate links.

The engine never sees affiliate links. They are looked up here only after the ladder is built
(plan §2), keyed by product ID, ISIN, account/platform or broker name.
"""
import hashlib
import json
from dataclasses import replace

from django.core.cache import cache
from django.utils import timezone

from planner import engine, optimizer, rate_risk
from planner import clock
from planner.models import Budget, Goal, LadderSettings, TaxProfile
from products.loader import active_snapshot
from products.models import AffiliateLink, Broker, UserBroker


def f(value, default=None):
    return float(value) if value is not None else default


DEFAULT_CURVE = "DE-GOV"
OIS_CURVE = "EUR-OIS"  # €STR swap curve: the market path of floating rates (sample values, see SOURCES.md)


def curve_for(snapshot, code=DEFAULT_CURVE):
    """The snapshot's yield curve with this code (falls back to the government curve), or None."""
    return snapshot.curves.filter(code=code).first() or snapshot.curves.exclude(code=OIS_CURVE).first()


def market_from_snapshot(snapshot, curve_code=DEFAULT_CURVE):
    quotes = []
    for p in snapshot.products.all().order_by("product_id"):
        quotes.append(optimizer.Quote(
            id=p.product_id, type=p.type, name=p.name, issuer=p.issuer, isin=p.isin, platform=p.platform or "Bank",
            country=p.issuer_country, rating=p.country_rating, insured=bool(p.deposit_insurance),
            insurance_limit=f(p.insurance_limit), yield_pa=f(p.yield_pa, 0.0), yield_as_of=p.yield_as_of,
            term_months=p.term_months, maturity=p.maturity_date, payouts_per_year=p.payouts_per_year,
            accumulating=p.accumulating, rate_basis=p.rate_basis, day_count=p.day_count,
            min_amount=f(p.min_amount, 0.0), max_amount=f(p.max_amount), tax_auto=p.tax_auto,
            ter_pa=f(p.ter_pa, 0.0), coupon_pa=f(p.coupon_pa, 0.0), price=f(p.price),
            promo_yield_pa=f(p.promo_yield_pa), promo_months=p.promo_months, promo_until=p.promo_until, target_customer=p.target_customer, eligible=p.eligible,
            fund_id=p.fund_id, replication=p.replication, avg_rating=p.avg_rating, duration=f(p.modified_duration),
        ))
    brokers = tuple(
        optimizer.BrokerQuote(
            name=b.name, fee_fixed=float(b.order_fee_fixed), fee_pct=float(b.order_fee_pct), fee_min=f(b.order_fee_min),
            fee_max=f(b.order_fee_max), free_from=f(b.order_fee_free_from), custody_month=float(b.custody_fee_month),
            min_bond_order=float(b.min_bond_order), cash_rate=float(b.cash_rate), cash_cap=f(b.cash_rate_cap),
            cash_payouts=b.cash_payouts_per_year, cash_tax_auto=b.cash_tax_auto, cash_insurance=b.cash_insurance,
            verified=b.verified, sample_fields=tuple(x for x in b.sample_fields.split(";") if x),
        ) for b in Broker.objects.all()
    )
    yc = curve_for(snapshot, curve_code)
    points = tuple(tuple(point) for point in (yc.points if yc else ()))
    # €STR has one source in the engine: the curve's short rate (the snapshot keeps the raw value).
    short = f(yc.short_rate) if yc and yc.short_rate is not None else f(snapshot.estr, 0.0)
    ois = snapshot.curves.filter(code=OIS_CURVE).first()
    float_curve = tuple(tuple(point) for point in ois.points) if ois else ()
    return optimizer.Market(tuple(quotes), brokers, snapshot.as_of, short, snapshot.kind, points,
                            yc.quote_type if yc else "par", yc.coupon_frequency if yc else 1, float_curve)


def settings_for(user):
    obj, _ = LadderSettings.objects.get_or_create(user=user)
    return obj


def tax_profile_for(user):
    obj, _ = TaxProfile.objects.get_or_create(user=user)
    return obj


def preferences_for(user):
    s = settings_for(user)
    return optimizer.Preferences(
        min_rating=s.min_rating, min_rung=float(s.min_rung),
        my_brokers=tuple(sorted(UserBroker.objects.filter(user=user).values_list("broker__name", flat=True))),
        max_accounts=s.max_accounts, hurdle=float(s.new_account_hurdle), share_class=s.share_class,
        excluded_asset_types=tuple(sorted(t for t in s.excluded_asset_types if t != engine.CALL_MONEY)),
        excluded_countries=tuple(sorted(s.excluded_countries)), tax_auto_only=s.tax_auto_only,
        rate_assumption=s.rate_assumption, **custom_curve_prefs(s),
        scenario=rate_risk.overlay_from(s.rate_scenario) if s.scenario_applied else None,
    )


def custom_curve_prefs(s):
    """The user's edited curve as engine inputs ({} = official data)."""
    c = s.custom_curve or {}
    if not c.get("points"):
        return {}
    return {"custom_curve": tuple((float(t), float(y)) for t, y in c["points"]),
            "custom_short_rate": float(c["short_rate"]) if c.get("short_rate") is not None else None}


def build_for(user, today=None, use_cache=True, rate_assumption=None, scenario=None):
    """Returns the ladder, or None if the user has no goals/budget or no snapshot is loaded.

    The result is cached under a hash of every input (snapshot, curve, brokers, goals, budget, payments,
    settings incl. the rate assumption and an edited curve, tax profile, date), so a page reload doesn't
    re-run the optimizer. `rate_assumption` overrides the user's choice (the universe page compares both).
    `scenario`: None = as the user set it (applied or not), False = without any rate scenario, an Overlay = this one.
    """
    from planner import tracking

    snapshot = active_snapshot()
    today = today or clock.today()
    # The tracked position: cash balance, investments held, only planned payments still ahead (planner.tracking).
    goals, budget, cashflows, holdings = tracking.engine_inputs(user, today)
    if snapshot is None or budget is None or not goals:
        return None
    prefs, profile = preferences_for(user), tax_profile_for(user).to_engine()
    if rate_assumption:
        prefs = replace(prefs, rate_assumption=rate_assumption)
    if scenario is not None:
        prefs = replace(prefs, scenario=scenario or None)
    curve_code = settings_for(user).curve_code
    brokers = list(Broker.objects.values_list("name", "order_fee_fixed", "order_fee_pct", "cash_rate", "cash_rate_cap",
                                              "min_bond_order", "verified"))
    key = "ladder:" + hashlib.sha256(json.dumps(
        [snapshot.content_hash, curve_code, str(brokers), str(goals), str(budget), str(cashflows), str(holdings),
         str(prefs), str(profile), today.isoformat()], default=str).encode()).hexdigest()
    if use_cache and (hit := cache.get(key)) is not None:
        return hit
    result = engine.build_ladder(goals, budget, cashflows, market_from_snapshot(snapshot, curve_code), prefs,
                                 profile, today, holdings)
    cache.set(key, result, 3600)
    return result


def affiliate_links(ladder):
    """Attach referral links after ranking: {rung key: AffiliateLink}."""
    links = {l.product_key: l for l in AffiliateLink.objects.filter(active=True)}
    found = {}
    for rung in ladder.rungs:
        q = rung.quote
        if q is None:
            continue
        broker = rung.option.broker.name if rung.option.broker else None
        for key in (q.id, q.isin, rung.option.account, broker):
            if key and key in links:
                found[rung.key] = links[key]
                break
    return found
