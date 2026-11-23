"""The "Track goals" page: confirm what happened, do what the plan says now, see what's coming (planner.tracking)."""
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from planner import ladder_service, tracking
from planner import clock
from planner.forms import HoldingForm, SettleForm
from planner.models import CashEvent, Goal, Holding, PlannedCashflow


def _ready(request):
    if tracking.budget_for(request.user) is None or not Goal.objects.filter(user=request.user).exists():
        messages.info(request, _("Set up your goals and budget first."))
        return False
    return True


@login_required
def month(request):
    if not _ready(request):
        return redirect("planner:start")
    user, today = request.user, clock.today()
    budget = tracking.budget_for(user)
    ladder = ladder_service.build_for(user)
    buys, keep = tracking.buy_actions(ladder, user, today)
    matured = list(tracking.matured_unconfirmed(user, today))
    balance = tracking.cash_balance(user, budget)
    holdings = list(Holding.objects.filter(user=user, status=Holding.Status.OPEN).select_related("goal"))
    context = {
        "today": today, "budget": budget, "balance": balance,
        "pending_payouts": sum((h.payout for h in matured), Decimal("0")),
        "saving_dates": tracking.saving_dates_due(user, today, budget),
        "past_cashflows": list(tracking.past_cashflows(user, today)),
        "matured": matured,
        "due_goals": list(tracking.due_goals(user, today)),
        "buys": buys, "keep": keep, "upcoming": tracking.upcoming(ladder, today),
        "holdings": holdings, "invested": sum((h.amount for h in holdings), Decimal("0")),
        "events": list(tracking.events_since(user, budget)[:30]),
        "older_events": CashEvent.objects.filter(user=user, created_at__lt=budget.cash_set_at).exists(),
        "scenario": bool(ladder and ladder.scenario),
    }
    context["to_confirm"] = (len(context["saving_dates"]) + len(context["past_cashflows"]) + len(matured)
                             + len(context["due_goals"]))
    return render(request, "track/month.html", context)


def _decimal(value, default):
    try:
        return max(Decimal("0"), Decimal(str(value).replace(",", ".")))
    except (InvalidOperation, TypeError):
        return default


@login_required
@require_POST
def checkin(request):
    """Monthly check-in: one amount per saving date (0 = saved nothing that month)."""
    user, today = request.user, clock.today()
    budget = tracking.budget_for(user)
    if budget is None:
        return redirect("planner:start")
    done = 0
    for period in tracking.saving_dates_due(user, today, budget):
        key = f"s-{period.isoformat()}"
        if key in request.POST:
            tracking.confirm_saving(user, period, _decimal(request.POST[key], budget.monthly_savings))
            done += 1
    if done:
        messages.success(request, _("Check-in saved (%(n)s month(s)). Your plan starts from the new balance.") % {"n": done})
    return redirect("track:month")


@login_required
@require_POST
def settle_payment(request, pk):
    cashflow = get_object_or_404(PlannedCashflow, pk=pk, user=request.user, status=PlannedCashflow.Status.PLANNED)
    if request.POST.get("happened") == "no":
        tracking.settle_cashflow(request.user, cashflow, happened=False)
        messages.success(request, _("“%(label)s” marked as not happened.") % {"label": cashflow.label})
        return redirect("track:month")
    form = SettleForm(request.POST)
    if not form.is_valid():
        messages.error(request, _("Please enter the amount and the date."))
        return redirect("track:month")
    tracking.settle_cashflow(request.user, cashflow, True, form.cleaned_data["amount"], form.cleaned_data["date"])
    text = _("“%(label)s”: €%(amount)s added to your cash balance.") if cashflow.direction == PlannedCashflow.Direction.INFLOW         else _("“%(label)s”: €%(amount)s taken from your cash balance.")
    messages.success(request, text % {"label": cashflow.label, "amount": f"{form.cleaned_data['amount']:,.2f}"})
    return redirect("track:month")


@login_required
def holding_new(request):
    """Record an investment: prefilled from a proposal of the plan (?rung=…) or entered by hand."""
    if not _ready(request):
        return redirect("planner:start")
    user, today = request.user, clock.today()
    initial, rung, cashflow_id = {"start": today, "tax_auto": True}, None, None
    key = request.GET.get("rung") or request.POST.get("rung")
    if key:
        ladder = ladder_service.build_for(user)
        for plan in (ladder.reserves + ladder.goals) if ladder else []:
            for r in plan.rungs:
                if r.key == key and r.quote is not None and not r.held:
                    rung = r
                    q = r.quote
                    initial.update({
                        "type": q.type, "name": q.name, "issuer": q.issuer, "account": r.option.provider,
                        "amount": round(Decimal(str(r.amount)), 2),
                        "rate_pa": round(Decimal(str(r.option.valuation.yield_used or q.yield_pa)), 3),
                        "maturity": r.maturity, "tax_auto": q.is_security or q.tax_auto == "yes",
                        "payout": round(Decimal(str(r.option.valuation.value_at_maturity)), 2),
                    })
                    if plan.is_reserve:
                        cashflow_id = plan.goal.id
                    else:
                        initial["goal"] = plan.goal.id
    form = HoldingForm(request.POST or None, initial=initial, user=user)
    if request.method == "POST" and form.is_valid():
        holding = form.save(commit=False)
        holding.user = user
        holding.product_id = (rung.quote.id if rung else "")[:60]
        if cashflow_id:
            holding.cashflow = PlannedCashflow.objects.filter(pk=cashflow_id, user=user).first()
        tracking.record_purchase(holding)
        messages.success(request, _("Recorded: €%(amount)s in %(name)s. Your plan now treats it as fixed and takes the money "
                                    "from your cash balance.") % {"amount": f"{holding.amount:,.2f}", "name": holding.name})
        return redirect("track:month")
    return render(request, "track/holding_form.html", {"form": form, "rung": rung, "key": key})


@login_required
@require_POST
def holding_payout(request, pk):
    holding = get_object_or_404(Holding, pk=pk, user=request.user, status=Holding.Status.OPEN)
    form = SettleForm(request.POST)
    if not form.is_valid():
        messages.error(request, _("Please enter the amount and the date."))
        return redirect("track:month")
    tracking.confirm_maturity(holding, form.cleaned_data["amount"], form.cleaned_data["date"])
    messages.success(request, _("€%(amount)s from %(name)s added to your cash balance.")
                     % {"amount": f"{form.cleaned_data['amount']:,.2f}", "name": holding.name})
    return redirect("track:month")


@login_required
@require_POST
def goal_done(request, pk):
    goal = get_object_or_404(Goal, pk=pk, user=request.user, status=Goal.Status.ACTIVE)
    form = SettleForm(request.POST)
    if not form.is_valid():
        messages.error(request, _("Please enter the amount and the date."))
        return redirect("track:month")
    tracking.confirm_goal(goal, form.cleaned_data["amount"], form.cleaned_data["date"])
    messages.success(request, _("Congratulations: “%(name)s” is done. €%(amount)s taken from your cash balance.")
                     % {"name": goal.name, "amount": f"{form.cleaned_data['amount']:,.2f}"})
    return redirect("track:month")


@login_required
@require_POST
def undo(request, pk):
    event = get_object_or_404(CashEvent, pk=pk, user=request.user)
    label = str(event.display_label)  # before undo: it may delete the holding the label is built from
    tracking.undo(event)
    messages.success(request, _("Undone: %(label)s.") % {"label": label})
    return redirect("track:month")


SIMULATED_YEARS = 10  # "Set date" range around today


def _back(request):
    target = request.POST.get("next") or request.META.get("HTTP_REFERER") or ""
    safe = url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()}, require_https=request.is_secure())
    return target if target and safe else "/"


@login_required
@require_POST
def set_date(request):
    """Test tool: simulate another date for this login (stored in the session)."""
    from datetime import date as _date

    from planner import clock

    if request.POST.get("action") == "today":
        request.session.pop(clock.SESSION_KEY, None)
        messages.success(request, _("Back to today's date."))
        return redirect(_back(request))
    try:
        target = _date.fromisoformat(request.POST.get("date", ""))
    except ValueError:
        messages.error(request, _("Please choose a date."))
        return redirect(_back(request))
    from planner.models import years_from

    real_today = timezone.localdate()
    if not years_from(real_today, -SIMULATED_YEARS) <= target <= years_from(real_today, SIMULATED_YEARS):
        messages.error(request, _("Pick a date within %(years)s years of today.") % {"years": SIMULATED_YEARS})
        return redirect(_back(request))
    request.session[clock.SESSION_KEY] = (target - real_today).days
    messages.success(request, _("Simulated date: %(d)s. Only you see it; “Back to today” ends it.") % {"d": f"{target:%d.%m.%Y}"})
    return redirect(_back(request))


@login_required
@require_POST
def reset_account(request):
    """Test tool: delete the tracking progress of this account (goals, budget and settings stay)."""
    tracking.reset_progress(request.user)
    request.user.tours_seen = []  # the guided tours start again, too
    request.user.save(update_fields=["tours_seen"])
    messages.success(request, _("Progress reset: confirmations, investments and statuses are deleted. Tracking starts "
                                "again from today."))
    return redirect("track:month")
