"""Django glue for the optimizer: snapshot → engine inputs → ladder → affiliate links.

The engine never sees affiliate links. They are looked up here only after the ladder is built
(plan §2), keyed by product ID, ISIN, account/platform or broker name.
"""
import hashlib
import json

from django.core.cache import cache
from django.utils import timezone

from planner import engine, optimizer
from planner.models import Budget, Goal, LadderSettings, TaxProfile
from products.loader import active_snapshot
from products.models import AffiliateLink, Broker, UserBroker


def f(value, default=None):
    return float(value) if value is not None else default


def market_from_snapshot(snapshot):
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
            promo_yield_pa=f(p.promo_yield_pa), promo_months=p.promo_months, target_customer=p.target_customer, eligible=p.eligible,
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
    curve = tuple(tuple(point) for point in snapshot.curve or ())
    return optimizer.Market(tuple(quotes), brokers, snapshot.as_of, f(snapshot.estr, 0.0), snapshot.kind, curve)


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
        my_brokers=frozenset(UserBroker.objects.filter(user=user).values_list("broker__name", flat=True)),
        max_accounts=s.max_accounts, hurdle=float(s.new_account_hurdle), share_class=s.share_class,
    )


def build_for(user, today=None, use_cache=True):
    """Returns the ladder, or None if the user has no goals/budget or no snapshot is loaded.

    The result is cached under a hash of every input (snapshot, brokers, goals, budget, payments,
    settings, tax profile, date), so a page reload doesn't re-run the optimizer.
    """
    snapshot = active_snapshot()
    budget = Budget.objects.filter(user=user).first()
    goals = [g.to_engine() for g in Goal.objects.filter(user=user, status=Goal.Status.ACTIVE)]
    if snapshot is None or budget is None or not goals:
        return None
    today = today or timezone.localdate()
    cashflows = [c.to_engine() for c in user.planned_cashflows.all()]
    prefs, profile = preferences_for(user), tax_profile_for(user).to_engine()
    brokers = list(Broker.objects.values_list("name", "order_fee_fixed", "order_fee_pct", "cash_rate", "cash_rate_cap",
                                              "min_bond_order", "verified"))
    key = "ladder:" + hashlib.sha256(json.dumps(
        [snapshot.content_hash, str(brokers), str(goals), str(budget.to_engine()), str(cashflows), str(prefs),
         str(profile), today.isoformat()], default=str).encode()).hexdigest()
    if use_cache and (hit := cache.get(key)) is not None:
        return hit
    result = engine.build_ladder(goals, budget.to_engine(), cashflows, market_from_snapshot(snapshot), prefs, profile, today)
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
