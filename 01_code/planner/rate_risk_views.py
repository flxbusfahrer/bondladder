"""Investment strategy → Interest rate risk: define a rate scenario, see the current plan in it, compare with the
plan that fits the scenario, apply or revert (planner.rate_risk)."""
from dataclasses import replace

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils.translation import gettext as _, gettext_lazy
from django.views.decorators.http import require_POST

from planner import clock, curves, ladder_service, optimizer, rate_risk, universe as universe_data
from planner.forms import ScenarioForm
from planner.views import _strategy_ready
from products.loader import active_snapshot

WORLDS = ("base", "scenario", "opposite")
PRESET_LABELS = {"hikes": gettext_lazy("ECB raises 4 × 25 bp"), "cuts": gettext_lazy("ECB cuts 4 × 25 bp"),
                 "up100": gettext_lazy("+1 pp shock in 6 months"), "down100": gettext_lazy("−1 pp shock in 6 months")}
ECB_WATCH_URL = "https://ecb-watch.eu"  # market-implied ECB rate probabilities, opened in a new window (not fetched)


def base_setup(user, today):
    """(market, prefs, base rate model without scenario) or None without product data."""
    snapshot = active_snapshot()
    if snapshot is None:
        return None
    settings_obj = ladder_service.settings_for(user)
    market = ladder_service.market_from_snapshot(snapshot, settings_obj.curve_code)
    prefs = ladder_service.preferences_for(user)
    base_model = optimizer.rate_model(market, replace(prefs, scenario=None), today)
    return market, prefs, base_model


def _tenors(snapshot, settings_obj):
    """Curve-change rows: overnight + the official curve's maturities [(key, years, label)]."""
    official = universe_data.official_curve(snapshot, settings_obj.curve_code) if snapshot else None
    if official is None:
        return []
    rows = [("short", 0.0, _("Overnight"))]
    for t, _y in official["points"]:
        key = f"p{int(t) if float(t).is_integer() else str(t).replace('.', '_')}"
        rows.append((key, float(t), f"{t:g} " + (_("year") if t == 1 else _("years"))))
    return rows


def _save(settings_obj, data):
    settings_obj.rate_scenario = data
    settings_obj.save(update_fields=["rate_scenario"])


def analysis(user, data, today):
    """Everything the page shows for a stored scenario, or None (no scenario, no data)."""
    ov = rate_risk.overlay_from(data)
    snapshot = active_snapshot()
    if ov is None or snapshot is None:
        return None
    ov = ov.after(today)
    if not ov.events:
        return None
    settings_obj = ladder_service.settings_for(user)
    current = ladder_service.build_for(user)
    if current is None:
        return None
    recommended = ladder_service.build_for(user, scenario=ov)
    market = ladder_service.market_from_snapshot(snapshot, settings_obj.curve_code)
    prefs = ladder_service.preferences_for(user)
    profile = ladder_service.tax_profile_for(user).to_engine()
    comparison = rate_risk.compare(current, recommended, market, prefs, ov, profile, today)
    cur, rec = comparison.current, comparison.recommended
    rows = []
    for g in cur["scenario"].goals:
        r = next((x for x in rec["scenario"].goals if x.key == g.key), None) if rec else None
        rows.append({"g": g, "rec": r})
    regret = [{"label": label, "current": cur[w].net, "recommended": rec[w].net if rec else None,
               "diff": comparison.regret(w)} for w, label in
              zip(WORLDS, (_("Rates as assumed (no scenario)"), _("Your scenario"), _("The opposite scenario")))]
    return {
        "overlay": ov, "comparison": comparison, "rows": rows, "regret": regret,
        "total_delta": cur["scenario"].delta, "total_parts": _sum_parts(cur["scenario"].goals),
        "blocks": rate_risk.building_blocks(current, recommended, today) if recommended else None,
        "today_current": rate_risk.today_actions(current, today),
        "today_recommended": rate_risk.today_actions(recommended, today) if recommended else [],
        "today_diff": rate_risk.today_diff(current, recommended, today) if recommended else [],
        "base_mode": prefs.rate_assumption, "applied": settings_obj.scenario_applied,
        "monthly_extra": sum(g.monthly_needed for g in cur["scenario"].goals),
    }


def _sum_parts(goals):
    out = {}
    for g in goals:
        for k, v in g.parts.items():
            out[k] = out.get(k, 0.0) + v
    return out


@login_required
def rate_risk_page(request):
    if not _strategy_ready(request):
        return redirect("planner:start")
    user, today = request.user, clock.today()
    settings_obj = ladder_service.settings_for(user)
    snapshot = active_snapshot()
    tenors = _tenors(snapshot, settings_obj)
    data = settings_obj.rate_scenario or {}
    form = None
    if request.method == "POST":
        action = request.POST.get("action", "save")
        name = action[7:] if action.startswith("preset:") else None
        if name in rate_risk.PRESETS:
            _save(settings_obj, {"events": rate_risk.preset_events(name, today), "applied": False,
                                 "beta_term": data.get("beta_term", curves.BETA_TERM_DEFAULT),
                                 "beta_call": data.get("beta_call", curves.BETA_CALL_DEFAULT)})
            _unapplied_note(request, data)
            return redirect("strategy:rate_risk")
        if action == "clear":
            _save(settings_obj, None)
            _unapplied_note(request, data)
            messages.success(request, _("Scenario removed."), extra_tags="toast")
            return redirect("strategy:rate_risk")
        form = ScenarioForm(request.POST, tenors=tenors)
        if form.is_valid():
            new = form.scenario()
            _save(settings_obj, new if new["events"] else None)
            _unapplied_note(request, data)
            return redirect("strategy:rate_risk")
    if form is None:
        form = ScenarioForm(initial=ScenarioForm.initial_from(data, tenors), tenors=tenors)
    past = rate_risk.past_events(data, today)
    setup = base_setup(user, today)
    chart = static = None
    if setup:
        _market, prefs, base_model = setup
        chart = rate_risk.chart_data(base_model, data, today)
        static = rate_risk.static_chart(chart)
    return render(request, "strategy/rate_risk.html", {
        "tab": "rate_risk", "form": form, "data": data, "past": past, "today": today,
        "presets": [(k, PRESET_LABELS.get(k, v[0])) for k, v in rate_risk.PRESETS.items()],
        "result": None if form.is_bound else analysis(user, data, today),
        "snapshot": snapshot, "chart": chart, "static": static,
        "custom_curve": bool(setup and setup[1].custom_curve),
        "base_mode": setup[1].rate_assumption if setup else "constant",
        "watch_url": ECB_WATCH_URL,
    })


def _unapplied_note(request, old):
    if (old or {}).get("applied"):
        messages.info(request, _("You changed the scenario, so your plan no longer follows it. Apply it again if you "
                                 "want to."))


@login_required
def rate_risk_apply(request):
    """GET: confirm (what changes today); POST: the plan follows the scenario from now on."""
    if not _strategy_ready(request):
        return redirect("planner:start")
    user, today = request.user, clock.today()
    settings_obj = ladder_service.settings_for(user)
    data = settings_obj.rate_scenario or {}
    result = analysis(user, data, today)
    if result is None:
        messages.error(request, _("There is no scenario to apply."))
        return redirect("strategy:rate_risk")
    if request.method == "POST":
        _save(settings_obj, {**data, "applied": True})
        messages.success(request, _("Your plan now follows your rate scenario. This is not a forecast; you can revert "
                                    "at any time on “Interest rate risk”."), extra_tags="toast")
        return redirect("strategy:plan")
    return render(request, "strategy/rate_risk_apply.html", {"tab": "rate_risk", "result": result, "today": today})


@login_required
@require_POST
def rate_risk_revert(request):
    settings_obj = ladder_service.settings_for(request.user)
    if settings_obj.rate_scenario:
        _save(settings_obj, {**settings_obj.rate_scenario, "applied": False})
    messages.success(request, _("Your plan no longer follows a rate scenario."), extra_tags="toast")
    back = {"plan": "strategy:plan", "month": "track:month"}  # fixed targets only (no open redirect)
    return redirect(back.get(request.POST.get("next"), "strategy:rate_risk"))
