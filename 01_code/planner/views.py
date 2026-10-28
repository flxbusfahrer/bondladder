from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from planner import engine, ladder_service, ladder_view
from planner.forms import BrokerAccountForm, BriefForm, BudgetForm, CashflowForm, GoalForm, LadderSettingsForm, TaxProfileForm
from planner.models import Budget, Goal, GoalBrief
from products.loader import active_snapshot
from products.models import Broker, UserBroker


def _goals(request):
    return Goal.objects.filter(user=request.user, status=Goal.Status.ACTIVE)


def _proposals(request):
    return Goal.objects.filter(user=request.user, status=Goal.Status.PROPOSED)


def _budget(request):
    return Budget.objects.filter(user=request.user).first()


def _feasibility(request):
    budget = _budget(request)
    goals = {g.pk: g for g in _goals(request)}
    if not budget or not goals:
        return None
    cashflows = [c.to_engine() for c in request.user.planned_cashflows.all()]
    result = engine.check_feasibility(
        [g.to_engine() for g in goals.values()], budget.to_engine(), cashflows, timezone.localdate()
    )
    return {
        "rows": [(goals[s.goal.id], s) for s in result.statuses],
        "uncovered": result.uncovered_payments,
        "all_on_track": all(s.on_track for s in result.statuses) and not result.uncovered_payments,
        "total_shortfall": sum((s.shortfall for s in result.statuses), 0),
        "short_count": sum(1 for s in result.statuses if not s.on_track),
    }


@login_required
def start(request):
    """Entry point of "Get started": send the user to the first unfinished step."""
    if not _goals(request).exists():
        return redirect("planner:goals")
    if not _budget(request):
        return redirect("planner:budget")
    return redirect("planner:overview")


@login_required
def goals(request, pk=None):
    # Editing also covers open suggestions; saving one turns it into an active goal.
    goal = get_object_or_404(Goal.objects.filter(user=request.user), pk=pk) if pk else Goal(user=request.user)
    brief = GoalBrief.objects.filter(user=request.user).first()
    form = GoalForm(request.POST or None, instance=goal, prefix="goal")
    if request.method == "POST" and form.is_valid():
        saved = form.save(commit=False)
        saved.status = Goal.Status.ACTIVE
        saved.save()
        for warning in saved.warnings():
            messages.warning(request, warning)
        messages.success(request, f"Goal “{saved.name}” saved." + ("" if pk else " Add another one or continue."))
        return redirect("planner:goals")

    has_goals = _goals(request).exists()
    tab = request.GET.get("tab") or ("manual" if (has_goals or brief or pk or request.method == "POST") else "describe")
    return render(request, "planner/goals.html", {
        "step": 1,
        "tab": tab,
        "form": form,
        "editing": goal if pk else None,
        "goals": _goals(request),
        "proposals": _proposals(request),
        "brief": brief,
        "brief_form": BriefForm(instance=brief),
    })


@login_required
@require_POST
def goal_delete(request, pk):
    goal = get_object_or_404(_goals(request), pk=pk)
    goal.delete()
    messages.success(request, f"Goal “{goal.name}” deleted.")
    return redirect("planner:goals")


@login_required
@require_POST
def proposal_accept(request, pk):
    goal = get_object_or_404(_proposals(request), pk=pk)
    goal.status = Goal.Status.ACTIVE
    goal.save(update_fields=["status"])
    messages.success(request, f"“{goal.name}” added to your goals.")
    return redirect("planner:budget" if request.POST.get("next") == "budget" else "planner:goals")


@login_required
@require_POST
def proposal_dismiss(request, pk):
    goal = get_object_or_404(_proposals(request), pk=pk)
    goal.delete()
    messages.success(request, f"Suggestion “{goal.name}” dismissed.")
    return redirect("planner:budget" if request.POST.get("next") == "budget" else "planner:goals")


@login_required
@require_POST
def brief_save(request):
    brief = GoalBrief.objects.filter(user=request.user).first() or GoalBrief(user=request.user)
    form = BriefForm(request.POST, instance=brief)
    if form.is_valid():
        form.save()
        messages.success(
            request,
            "Description saved. Automatic structuring with AI is coming soon; for now it stays next to the "
            "manual form so you can turn it into goals.",
        )
        return redirect(reverse("planner:goals") + "?tab=manual")
    messages.error(request, "; ".join(e for errors in form.errors.values() for e in errors))
    return redirect("planner:goals")


@login_required
@require_POST
def brief_delete(request):
    GoalBrief.objects.filter(user=request.user).delete()
    messages.success(request, "Description deleted.")
    return redirect("planner:goals")


@login_required
def budget(request):
    if not _goals(request).exists():
        messages.info(request, "Add at least one goal first.")
        return redirect("planner:goals")
    budget = _budget(request)
    form = BudgetForm(request.POST or None, instance=budget or Budget(user=request.user), prefix="budget")
    if request.method == "POST" and form.is_valid():
        saved = form.save(commit=False)
        if budget and form.has_changed() and "monthly_savings" in form.changed_data:
            saved.method = Budget.Method.MANUAL
        saved.save()
        messages.success(request, "Budget saved.")
        return redirect("planner:budget")
    return render(request, "planner/budget.html", {
        "step": 2,
        "form": form,
        "budget": budget,
        "cashflow_form": CashflowForm(prefix="cf"),
        "cashflows": request.user.planned_cashflows.all(),
        "feasibility": _feasibility(request),
        "summary": getattr(request.user, "statement_summary", None),
        "proposals": _proposals(request),
    })


@login_required
@require_POST
def cashflow_add(request):
    form = CashflowForm(request.POST, prefix="cf")
    form.instance.user = request.user
    if form.is_valid():
        form.save()
        messages.success(request, "Planned payment added.")
    else:
        messages.error(request, "Planned payment not saved: " + "; ".join(e for errs in form.errors.values() for e in errs))
    return redirect("planner:budget")


@login_required
@require_POST
def cashflow_delete(request, pk):
    get_object_or_404(request.user.planned_cashflows, pk=pk).delete()
    messages.success(request, "Planned payment deleted.")
    return redirect("planner:budget")


@login_required
def overview(request):
    if not _goals(request).exists() or not _budget(request):
        return redirect("planner:start")
    return render(request, "planner/overview.html", {
        "step": 3,
        "goals": _goals(request),
        "budget": _budget(request),
        "cashflows": request.user.planned_cashflows.all(),
        "feasibility": _feasibility(request),
    })


@login_required
def ladder(request):
    if not _goals(request).exists() or not _budget(request):
        return redirect("planner:start")
    result = ladder_service.build_for(request.user)
    context = {"step": 3, "ladder": result}
    if result is not None:
        today = timezone.localdate()
        context["flows"] = [(plan, ladder_view.goal_flow(plan, today), f"flow-{plan.key}")
                            for plan in result.reserves + result.goals]
        my_fsa = dict(UserBroker.objects.filter(user=request.user).values_list("broker__name", "current_fsa"))
        this_year = timezone.localdate().year
        fsa_years = {y: lines for y, lines in result.tax.fsa.items() if lines}
        fsa_year = this_year + 1 if this_year + 1 in fsa_years else min(fsa_years, default=None)
        context.update({
            "links": ladder_service.affiliate_links(result),
            "profile": ladder_service.tax_profile_for(request.user),
            "fsa_year": fsa_year,
            "fsa_lines": [(line, my_fsa.get(line.institution)) for line in fsa_years.get(fsa_year, [])],
            "kap_years": [(y, items) for y, items in sorted(result.tax.tax_return_items.items()) if items],
            "snapshot": active_snapshot(),
            "rate_pct": round(result.tax.profile.rate * 100, 3),
        })
    return render(request, "planner/ladder.html", context)


@login_required
def plan_settings(request):
    settings_obj = ladder_service.settings_for(request.user)
    profile = ladder_service.tax_profile_for(request.user)
    brokers = list(Broker.objects.all())
    mine = {ub.broker_id: ub for ub in UserBroker.objects.filter(user=request.user)}
    data = request.POST if request.method == "POST" else None
    settings_form = LadderSettingsForm(data, instance=settings_obj, prefix="s")
    tax_form = TaxProfileForm(data, instance=profile, prefix="t")
    broker_forms = [
        (b, BrokerAccountForm(data, prefix=f"b{b.pk}", initial={
            "has_account": b.pk in mine, "current_fsa": mine[b.pk].current_fsa if b.pk in mine else None,
        }))
        for b in brokers
    ]
    if request.method == "POST" and settings_form.is_valid() and tax_form.is_valid() \
            and all(f.is_valid() for _, f in broker_forms):
        settings_form.save()
        tax_form.save()
        for broker, form in broker_forms:
            if form.cleaned_data["has_account"]:
                UserBroker.objects.update_or_create(
                    user=request.user, broker=broker, defaults={"current_fsa": form.cleaned_data["current_fsa"]},
                )
            else:
                UserBroker.objects.filter(user=request.user, broker=broker).delete()
        messages.success(request, "Settings saved. Your ladder has been recalculated.")
        return redirect("planner:ladder")
    return render(request, "planner/settings.html", {
        "step": 3, "settings_form": settings_form, "tax_form": tax_form, "broker_forms": broker_forms,
    })


def how_we_rank(request):
    from products.models import Product

    snapshot = active_snapshot()
    etfs = Product.objects.filter(snapshot=snapshot, type__in=["tm_etf", "mm_etf"]).order_by("type", "maturity_date", "name") \
        if snapshot else []
    return render(request, "planner/how_we_rank.html", {
        "snapshot": snapshot, "etfs": etfs, "brokers": Broker.objects.all(),
        "backtest": _backtest_summary(),
    })


def _backtest_summary():
    from planner import backtest

    return backtest.load_summary()
