"""Plan → do → track: what actually happened, and what the plan therefore starts from.

The cash balance (current account + call money) is the amount the user last entered on the budget page
plus every confirmed CashEvent since then. Confirmations come from the "Track goals" page:
- monthly check-in: did you put your savings aside? (one per saving date since the amount was entered)
- planned payments whose date has passed: did they happen, and how much? (they no longer count as planned)
- investments bought ("I did this" on a proposal, or entered by hand) and paid out at maturity
- goals whose date has come: was the money used?
Each confirmation can be undone. The optimizer then plans from today's real position: the cash balance,
the investments the user holds, and only future planned payments.
"""
from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from planner import optimizer, valuation as val
from planner import clock
from planner.models import Budget, CashEvent, Goal, Holding, PlannedCashflow

ZERO = Decimal("0")
UPCOMING_DAYS = 45


# --- position ----------------------------------------------------------------------------------------

def budget_for(user):
    return Budget.objects.filter(user=user).first()


def events_since(user, budget):
    return CashEvent.objects.filter(user=user, created_at__gte=budget.cash_set_at)


def cash_balance(user, budget=None):
    """Confirmed cash: the entered amount plus every confirmed event since it was entered."""
    budget = budget or budget_for(user)
    if budget is None:
        return ZERO
    return budget.starting_capital + sum((e.amount for e in events_since(user, budget)), ZERO)


def matured_unconfirmed(user, today):
    return Holding.objects.filter(user=user, status=Holding.Status.OPEN, maturity__lte=today)


def cash_available(user, today, budget=None):
    """What the plan may use today: confirmed cash plus payouts that should have arrived (matured, not yet
    confirmed). Never below zero."""
    expected = sum((h.payout for h in matured_unconfirmed(user, today)), ZERO)
    return max(ZERO, cash_balance(user, budget) + expected)


def engine_inputs(user, today):
    """(goals, budget, cashflows, holdings) for the optimizer, from the tracked position.

    - goals: active ones; a goal whose earliest date has passed is due today (until confirmed on "Track goals");
    - budget: the available cash, monthly savings from the next saving date after the last cash entry;
    - cashflows: planned payments that are still ahead (past ones are asked about instead of counted again);
    - holdings: open investments that haven't matured yet (matured ones are counted as cash).
    """
    budget = budget_for(user)
    goals = []
    for g in Goal.objects.filter(user=user, status=Goal.Status.ACTIVE):
        eg = g.to_engine()
        if eg.earliest_date and eg.earliest_date < today:
            eg = replace(eg, earliest_date=today, target_date=max(today, eg.target_date or today))
        goals.append(eg)
    engine_budget = budget.to_engine(cash_available(user, today, budget), today) if budget else None
    cashflows = [c.to_engine() for c in PlannedCashflow.objects.filter(
        user=user, status=PlannedCashflow.Status.PLANNED, date__gte=today)]
    holdings = [optimizer.Holding(
        id=h.pk, type=h.type, name=h.name, issuer=h.issuer, account=h.account, amount=float(h.amount),
        rate=float(h.rate_pa), start=h.start, maturity=h.maturity, payout=float(h.payout), tax_auto=h.tax_auto,
        goal_id=h.goal_id if h.goal_id and h.goal and h.goal.status == Goal.Status.ACTIVE else None,
        cashflow_id=h.cashflow_id, product_id=h.product_id,
    ) for h in Holding.objects.filter(user=user, status=Holding.Status.OPEN, maturity__gt=today).select_related("goal")]
    return goals, engine_budget, cashflows, holdings


# --- to-dos ------------------------------------------------------------------------------------------

def saving_dates_due(user, today, budget=None):
    """Saving dates since the cash was last entered that haven't been checked in yet."""
    budget = budget or budget_for(user)
    if budget is None or budget.monthly_savings <= 0:
        return []
    anchor = budget.cash_set_at.date()
    done = set(events_since(user, budget).filter(kind=CashEvent.Kind.CHECKIN).values_list("period", flat=True))
    out, k = [], 1
    while True:
        d = val.add_months(anchor, k)
        if d > today:
            return out
        if d not in done:
            out.append(d)
        k += 1


def past_cashflows(user, today):
    return PlannedCashflow.objects.filter(user=user, status=PlannedCashflow.Status.PLANNED, date__lt=today)


def due_goals(user, today):
    return Goal.objects.filter(user=user, status=Goal.Status.ACTIVE, earliest_date__lte=today)


def todo_count(user, today):
    """Open confirmations (shown as a badge in the navigation; no optimizer run)."""
    budget = budget_for(user)
    if budget is None:
        return 0
    return (len(saving_dates_due(user, today, budget)) + past_cashflows(user, today).count()
            + matured_unconfirmed(user, today).count() + due_goals(user, today).count())


FIXED_TYPES = ("fixed_deposit", "bund", "tm_etf")


def buy_actions(ladder, user, today):
    """What the plan says to do now: fixed-rate rungs to buy today, and money to keep in call money."""
    if ladder is None:
        return [], []
    buys, keep = [], []
    for plan in ladder.reserves + ladder.goals:
        for r in plan.rungs:
            if r.held or r.quote is None or r.start > today or r.tranche.kind == "reinvest":
                continue
            item = {"plan": plan, "rung": r}
            (buys if r.quote.type in FIXED_TYPES else keep).append(item)
    return buys, keep


def upcoming(ladder, today, days=UPCOMING_DAYS):
    if ladder is None:
        return []
    until = today + timedelta(days=days)
    return [i for i in ladder.calendar if today < i.date <= until and i.kind in ("buy", "payout", "goal", "payment")]


# --- confirmations (each creates one CashEvent; undo deletes it and restores the state) ----------------

@transaction.atomic
def confirm_saving(user, period, amount):
    return CashEvent.objects.create(user=user, kind=CashEvent.Kind.CHECKIN, date=period, period=period,
                                    amount=amount, label=f"Monthly saving {period:%b %Y}")


@transaction.atomic
def settle_cashflow(user, cashflow, happened, amount=None, when=None):
    """A planned payment whose date has passed: it happened (cash moves by the actual amount) or it didn't."""
    if not happened:
        cashflow.status = PlannedCashflow.Status.SKIPPED
        cashflow.save(update_fields=["status"])
        return None
    amount = cashflow.amount if amount is None else amount
    signed = amount if cashflow.direction == PlannedCashflow.Direction.INFLOW else -amount
    cashflow.status = PlannedCashflow.Status.DONE
    cashflow.save(update_fields=["status"])
    return CashEvent.objects.create(
        user=user, kind=CashEvent.Kind.INCOME if signed > 0 else CashEvent.Kind.PAYMENT, date=when or cashflow.date,
        amount=signed, label=cashflow.label, cashflow=cashflow)


@transaction.atomic
def record_purchase(holding):
    """An investment bought: it becomes a holding, and the money leaves the cash balance."""
    holding.save()
    return CashEvent.objects.create(user=holding.user, kind=CashEvent.Kind.PURCHASE, date=holding.start,
                                    amount=-holding.amount, label=f"Bought: {holding.name} ({holding.issuer})",
                                    holding=holding, goal=holding.goal)


@transaction.atomic
def confirm_maturity(holding, amount, when):
    holding.status = Holding.Status.CLOSED
    holding.save(update_fields=["status"])
    return CashEvent.objects.create(user=holding.user, kind=CashEvent.Kind.MATURITY, date=when, amount=amount,
                                    label=f"Paid out: {holding.name} ({holding.issuer})", holding=holding)


@transaction.atomic
def confirm_goal(goal, amount, when):
    """The goal's money was used: the goal is achieved and the amount leaves the cash balance."""
    goal.status = Goal.Status.DONE
    goal.save(update_fields=["status"])
    return CashEvent.objects.create(user=goal.user, kind=CashEvent.Kind.GOAL, date=when, amount=-amount,
                                    label=f"Goal: {goal.name}", goal=goal)


@transaction.atomic
def undo(event):
    """Take a confirmation back: delete the event and restore what it changed."""
    if event.kind in (CashEvent.Kind.INCOME, CashEvent.Kind.PAYMENT) and event.cashflow_id:
        PlannedCashflow.objects.filter(pk=event.cashflow_id).update(status=PlannedCashflow.Status.PLANNED)
    elif event.kind == CashEvent.Kind.PURCHASE and event.holding_id:
        Holding.objects.filter(pk=event.holding_id).delete()
    elif event.kind == CashEvent.Kind.MATURITY and event.holding_id:
        Holding.objects.filter(pk=event.holding_id).update(status=Holding.Status.OPEN)
    elif event.kind == CashEvent.Kind.GOAL and event.goal_id:
        Goal.objects.filter(pk=event.goal_id).update(status=Goal.Status.ACTIVE)
    event.delete()


def reset_cash(budget, amount):
    """The user entered their cash anew: it replaces the tracked balance from now on."""
    budget.starting_capital = amount
    budget.cash_set_at = clock.now()


def expected_payout(amount, rate_pct, start, maturity):
    """Payout at maturity if the user doesn't give one: annual compounding at the stated rate."""
    years = max(0, (maturity - start).days) / 365
    return (Decimal(amount) * Decimal((1 + float(rate_pct) / 100) ** years)).quantize(Decimal("0.01"))


def today():
    return clock.today()



@transaction.atomic
def reset_progress(user):
    """Test tool: forget everything confirmed (cash events, investments, payment and goal statuses) and start the
    tracking afresh from now. Goals, budget, planned payments and settings stay."""
    CashEvent.objects.filter(user=user).delete()
    Holding.objects.filter(user=user).delete()
    PlannedCashflow.objects.filter(user=user).exclude(status=PlannedCashflow.Status.PLANNED).update(
        status=PlannedCashflow.Status.PLANNED)
    Goal.objects.filter(user=user, status=Goal.Status.DONE).update(status=Goal.Status.ACTIVE)
    Budget.objects.filter(user=user).update(cash_set_at=clock.now())
