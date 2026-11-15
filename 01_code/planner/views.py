from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.http import HttpResponseNotAllowed
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from planner import engine, ladder_service, ladder_view, universe as universe_data
from planner import clock
from planner.forms import (
    BrokerAccountForm, BriefForm, BudgetForm, CashflowForm, CurveForm, GoalForm, LadderSettingsForm, TaxProfileForm,
    UniverseForm,
)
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
    from planner import tracking

    today = clock.today()
    goals = {g.pk: g for g in _goals(request)}
    engine_goals, budget, cashflows, _holdings = tracking.engine_inputs(request.user, today)
    if not budget or not goals:
        return None
    result = engine.check_feasibility(engine_goals, budget, cashflows, today)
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
        messages.success(request, _("Goal “%(name)s” saved.") % {"name": saved.name}
                         + ("" if pk else " " + _("Add another one or continue.")))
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
    messages.success(request, _("Goal “%(name)s” deleted.") % {"name": goal.name})
    return redirect("planner:goals")


@login_required
@require_POST
def proposal_accept(request, pk):
    goal = get_object_or_404(_proposals(request), pk=pk)
    goal.status = Goal.Status.ACTIVE
    goal.save(update_fields=["status"])
    messages.success(request, _("“%(name)s” added to your goals.") % {"name": goal.name})
    return redirect("planner:budget" if request.POST.get("next") == "budget" else "planner:goals")


@login_required
@require_POST
def proposal_dismiss(request, pk):
    goal = get_object_or_404(_proposals(request), pk=pk)
    goal.delete()
    messages.success(request, _("Suggestion “%(name)s” dismissed.") % {"name": goal.name})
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
    messages.success(request, _("Description deleted."))
    return redirect("planner:goals")


@login_required
def budget(request):
    if not _goals(request).exists():
        messages.info(request, _("Add at least one goal first."))
        return redirect("planner:goals")
    from planner import tracking

    budget = _budget(request)
    base = budget.starting_capital if budget else None
    balance = tracking.cash_balance(request.user, budget) if budget else None
    # The field shows the tracked balance; changing it replaces the balance from now on (planner.tracking).
    form = BudgetForm(request.POST or None, instance=budget or Budget(user=request.user), prefix="budget",
                      initial={"starting_capital": balance} if budget else None)
    if request.method == "POST" and form.is_valid():
        saved = form.save(commit=False)
        if budget and form.has_changed() and "monthly_savings" in form.changed_data:
            saved.method = Budget.Method.MANUAL
        if budget and "starting_capital" in form.changed_data:
            tracking.reset_cash(saved, form.cleaned_data["starting_capital"])
        elif budget:
            saved.starting_capital = base  # unchanged: keep the tracked balance as it is
        saved.save()
        messages.success(request, _("Budget saved."))
        return redirect("planner:budget")
    return render(request, "planner/budget.html", {
        "step": 2,
        "form": form,
        "budget": budget,
        "cashflow_form": CashflowForm(prefix="cf"), "today": clock.today(),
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
        messages.success(request, _("Planned payment added."))
    else:
        messages.error(request, _("Planned payment not saved:") + " " + "; ".join(e for errs in form.errors.values() for e in errs))
    return redirect("planner:budget")


@login_required
@require_POST
def cashflow_delete(request, pk):
    get_object_or_404(request.user.planned_cashflows, pk=pk).delete()
    messages.success(request, _("Planned payment deleted."))
    return redirect("planner:budget")


@login_required
def overview(request):
    if not _goals(request).exists() or not _budget(request):
        return redirect("planner:start")
    from planner import tracking

    return render(request, "planner/overview.html", {
        "step": 3, "cash": tracking.cash_available(request.user, clock.today()),
        "goals": _goals(request),
        "budget": _budget(request),
        "cashflows": request.user.planned_cashflows.all(),
        "feasibility": _feasibility(request),
    })


def _strategy_ready(request):
    """Investment-strategy pages need goals and a budget first."""
    if _goals(request).exists() and _budget(request):
        return True
    messages.info(request, _("Set up your goals and budget first; the investment strategy builds on them."))
    return False


@login_required
def strategy_start(request):
    if not _strategy_ready(request):
        return redirect("planner:start")
    saved = ladder_service.settings_for(request.user).universe_saved_at
    return redirect("strategy:plan" if saved else "strategy:universe")


@login_required
def universe(request):
    if not _strategy_ready(request):
        return redirect("planner:start")
    settings_obj = ladder_service.settings_for(request.user)
    prefs = ladder_service.preferences_for(request.user)
    data = universe_data.page_data(request.user, prefs)
    codes = [c["code"] for _, items in data["bands"] for c in items] if data else []
    form = UniverseForm(request.POST or None, instance=settings_obj, prefix="u", country_codes=codes)
    panel = universe_data.curve_panel(settings_obj, data["snapshot"]) if data else None
    # The yield curve is part of the same form (one "Save and recalculate"); it's saved only if it changed.
    with_curve = panel is not None and request.method == "POST" and "c-short" in request.POST
    curve_form = CurveForm(request.POST if with_curve else None, rows=panel["rows"], prefix="c") if panel else None
    if request.method == "POST" and form.is_valid() and (not with_curve or curve_form.is_valid()):
        form.save()
        text = _("Investment universe saved.")
        if with_curve:
            official = panel["official"]
            curve = curve_form.curve()
            if not _same_curve(curve, universe_data.effective_curve(settings_obj, official)):
                text += " " + _store_curve(settings_obj, official, curve)
        messages.success(request, text + " " + _("Your ladder has been recalculated."), extra_tags="toast")
        return redirect("strategy:plan")
    selected = set(form["countries"].value() or [])
    countries = [c for _, items in data["bands"] for c in items] if data else []
    eligible = [c for c in countries if not c["below_min"]]
    return render(request, "strategy/universe.html", {
        "tab": "universe", "form": form, "data": data, "selected_countries": selected,
        "countries_included": sum(1 for c in eligible if c["code"] in selected), "countries_eligible": len(eligible),
        "asset_help": universe_data.ASSET_HELP, "panel": panel,
        "curve_form": curve_form,
        "comparison": _rate_comparison(request.user),
    })


def _rate_comparison(user):
    """Both rate assumptions side by side (each run is cached), so the choice is concrete."""
    a = ladder_service.build_for(user, rate_assumption="constant", scenario=False)
    b = ladder_service.build_for(user, rate_assumption="forward", scenario=False)
    if a is None or b is None:
        return None

    def summary(ladder):
        dated = [p for p in ladder.goals if p.goal.earliest_date]
        return {"on_track": ladder.on_track_count, "goals": len(ladder.goals), "free": ladder.free_total,
                "shortfall": sum(p.shortfall for p in ladder.goals), "after_tax": sum(p.after_tax for p in dated),
                "monthly_all": ladder.monthly_needed_all}

    sa, sb = summary(a), summary(b)
    return {"constant": sa, "forward": sb, "free_diff": sb["free"] - sa["free"],
            "value_diff": sb["after_tax"] - sa["after_tax"], "shortfall_diff": sb["shortfall"] - sa["shortfall"]}


@login_required
@require_POST
def curve_save(request):
    """Save, shift, reset or rebase the user's yield curve (plan §5.5)."""
    if not _strategy_ready(request):
        return redirect("planner:start")
    settings_obj = ladder_service.settings_for(request.user)
    snapshot = active_snapshot()
    official = universe_data.official_curve(snapshot, settings_obj.curve_code)
    if official is None:
        messages.error(request, _("No yield curve in the product data."))
        return redirect("strategy:universe")
    action = request.POST.get("action", "save")
    target = reverse("strategy:universe") + "#curve"
    if action == "reset":
        settings_obj.custom_curve, settings_obj.custom_curve_base_as_of = None, None
        settings_obj.save(update_fields=["custom_curve", "custom_curve_base_as_of"])
        messages.success(request, _("Yield curve reset to the official data.") + " " + _("Your ladder has been recalculated."), extra_tags="toast")
        return redirect(target)
    if action == "rebase":
        # Move the user's edits onto the newer official data as differences per tenor.
        old = settings_obj.custom_curve or {}
        old_base = old.get("base") or {}
        old_pts, base_pts = dict((t, y) for t, y in old.get("points", [])), dict((t, y) for t, y in old_base.get("points", []))
        points = [[t, round(y + old_pts.get(t, y) - base_pts.get(t, old_pts.get(t, y)), 4)] for t, y in official["points"]]
        short_diff = (old.get("short_rate") or 0) - (old_base.get("short_rate") or old.get("short_rate") or 0)
        curve = {"short_rate": round(official["short_rate"] + short_diff, 4), "points": points}
    else:
        panel = universe_data.curve_panel(settings_obj, snapshot)
        form = CurveForm(request.POST, rows=panel["rows"], prefix="c")
        if not form.is_valid():
            errors = "; ".join(f"{form.fields[k].label}: {e}" for k, errs in form.errors.items() for e in errs)
            messages.error(request, _("Curve not saved:") + " " + errors)
            return redirect(target)
        curve = form.curve()
    messages.success(request, _store_curve(settings_obj, official, curve))
    return redirect(target)


def _same_curve(a, b):
    """Two curves {short_rate, points} equal to 0.05 bp."""
    pts_b = dict((float(t), float(y)) for t, y in b["points"])
    return abs((a["short_rate"] or 0) - (b["short_rate"] or 0)) < 0.0005 and len(a["points"]) == len(pts_b) and all(
        abs(float(y) - pts_b.get(float(t), float(y) + 1)) < 0.0005 for t, y in a["points"])


def _store_curve(settings_obj, official, curve):
    """Save the user's curve (or clear it if it equals the official one). Returns the message."""
    if _same_curve(curve, official):
        settings_obj.custom_curve, settings_obj.custom_curve_base_as_of = None, None
        text = _("Your ladder uses the official yield curve.")
    else:
        base = {"short_rate": official["short_rate"], "points": [[t, y] for t, y in official["points"]],
                "as_of": official["as_of"].isoformat()}
        settings_obj.custom_curve = {**curve, "base": base}
        settings_obj.custom_curve_base_as_of = official["as_of"]
        text = _("Your yield curve is saved.")
    settings_obj.save(update_fields=["custom_curve", "custom_curve_base_as_of"])
    return text


@login_required
def ladder(request):
    if not _strategy_ready(request):
        return redirect("planner:start")
    result = ladder_service.build_for(request.user)
    context = {"tab": "plan", "ladder": result, "universe": _universe_summary(request.user)}
    if result is not None:
        today = clock.today()
        context["flows"] = [(plan, ladder_view.goal_flow(plan, today, result.text_mode), f"flow-{plan.key}")
                            for plan in result.reserves + result.goals]
        my_fsa = dict(UserBroker.objects.filter(user=request.user).values_list("broker__name", "current_fsa"))
        this_year = clock.today().year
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
def cashflows(request):
    if not _strategy_ready(request):
        return redirect("planner:start")
    return render(request, "planner/cashflows.html",
                  {"tab": "cashflows", "ladder": ladder_service.build_for(request.user)})


def _universe_summary(user):
    """One line for the plan page, e.g. 'All asset types · rating A- or better · 2 countries excluded'."""
    from planner.forms import TYPE_NAMES

    s = ladder_service.settings_for(user)
    excluded = [str(TYPE_NAMES[t]) for t in s.excluded_asset_types if t in TYPE_NAMES]
    parts = [_("All asset types") if not excluded else _("Without %(types)s") % {"types": ", ".join(excluded)},
             _("rating %(r)s or better") % {"r": s.min_rating}]
    if s.excluded_countries:
        parts.append(_("%(n)s country/countries excluded") % {"n": len(s.excluded_countries)})
    if s.tax_auto_only:
        parts.append(_("only automatic tax deduction"))
    return " · ".join(parts)


@login_required
def plan_settings(request):
    if not _strategy_ready(request):
        return redirect("planner:start")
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
        messages.success(request, _("Settings saved.") + " " + _("Your ladder has been recalculated."), extra_tags="toast")
        return redirect("strategy:plan")
    return render(request, "planner/settings.html", {
        "tab": "settings", "settings_form": settings_form, "tax_form": tax_form, "broker_forms": broker_forms,
    })


def how_we_rank(request):
    from products.models import Product

    snapshot = active_snapshot()
    etfs = Product.objects.filter(snapshot=snapshot, type__in=["tm_etf", "mm_etf"]).order_by("type", "maturity_date", "name") \
        if snapshot else []
    return render(request, "planner/how_we_rank.html", {
        "tab": "how", "snapshot": snapshot, "etfs": etfs, "brokers": Broker.objects.all(),
        "backtest": _backtest_summary(),
    })


def _backtest_summary():
    from planner import backtest

    return backtest.load_summary()


def moved(name):
    """Old planner URLs (bookmarks): GET redirects to the new page; anything else must use the new URL."""
    def view(request, *args, **kwargs):
        if request.method not in ("GET", "HEAD"):
            return HttpResponseNotAllowed(["GET", "HEAD"])
        target = reverse(name)
        if request.META.get("QUERY_STRING"):
            target += "?" + request.META["QUERY_STRING"]
        return redirect(target, permanent=False)
    return view
