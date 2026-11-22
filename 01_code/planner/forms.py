from django import forms
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from planner import curves, engine
from planner import clock
from planner.models import Budget, Goal, GoalBrief, Holding, LadderSettings, PlannedCashflow, TaxProfile

DATE = forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")

# Asset type names for forms (translated); the engine keeps its own English labels.
TYPE_NAMES = {engine.CALL_MONEY: _("Call money"), engine.FIXED_DEPOSIT: _("Fixed deposit"), engine.BUND: _("Bund"),
              engine.TM_ETF: _("Target-maturity ETF"), engine.MM_ETF: _("Money-market ETF")}


class GoalForm(forms.ModelForm):
    class Meta:
        model = Goal
        fields = ["name", "amount", "target_date", "earliest_date", "liquidity", "priority"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": _("e.g. Master's degree")}),
            "target_date": DATE,
            "earliest_date": DATE,
            "liquidity": forms.RadioSelect,
        }
        labels = {"name": _("Name"), "amount": _("Amount (€)"), "target_date": _("Target date"),
                  "earliest_date": _("Earliest date"), "liquidity": _("Liquidity"), "priority": _("Priority")}


class BriefForm(forms.ModelForm):
    class Meta:
        model = GoalBrief
        fields = ["text"]
        labels = {"text": _("Describe what you're saving for")}
        widgets = {
            "text": forms.Textarea(attrs={
                "rows": 7,
                "placeholder": _("e.g. I want to start my Master's in autumn 2028 and need about €8,000 by then. "
                                 "I'd also like a used car around 2030 and always keep €2,000 for emergencies."),
            })
        }


class BudgetForm(forms.ModelForm):
    class Meta:
        model = Budget
        fields = ["monthly_savings", "starting_capital"]


class CashflowForm(forms.ModelForm):
    class Meta:
        model = PlannedCashflow
        fields = ["label", "direction", "amount", "date", "certain"]
        widgets = {"date": DATE, "label": forms.TextInput(attrs={"placeholder": _("e.g. Christmas bonus")})}
        labels = {"label": _("Label"), "direction": _("Direction"), "amount": _("Amount (€)"), "date": _("Date")}


class LadderSettingsForm(forms.ModelForm):
    class Meta:
        model = LadderSettings
        fields = ["min_rung", "new_account_hurdle", "max_accounts"]


class AssetTypeWidget(forms.CheckboxSelectMultiple):
    """Call money is shown ticked and disabled: it's always part of the universe."""

    def create_option(self, name, value, label, selected, index, subindex=None, attrs=None):
        option = super().create_option(name, value, label, selected, index, subindex, attrs)
        if value == engine.CALL_MONEY:
            option["attrs"]["disabled"] = True
            option["selected"] = True
            option["attrs"]["checked"] = True
        return option


class UniverseForm(forms.ModelForm):
    """What the optimizer may invest in (plan §4). The model stores exclusions; the form shows inclusions."""

    asset_types = forms.MultipleChoiceField(label=_("Asset types"), required=False, widget=AssetTypeWidget)
    countries = forms.MultipleChoiceField(label=_("Countries for bank deposits"), required=False,
                                          widget=forms.CheckboxSelectMultiple)

    class Meta:
        model = LadderSettings
        fields = ["min_rating", "tax_auto_only", "share_class", "rate_assumption"]
        labels = {"min_rating": _("Minimum rating"), "share_class": _("ETF share class")}
        widgets = {"rate_assumption": forms.RadioSelect}
        help_texts = {"min_rating": _("S&P rating of the bank's country (deposits) or the fund's average rating "
                                      "(target-maturity ETFs). German Bunds are AAA.")}

    def __init__(self, *args, country_codes=(), **kwargs):
        super().__init__(*args, **kwargs)
        from planner.universe import ASSET_TYPES

        self.country_codes = list(country_codes)
        self.fields["asset_types"].choices = [(t, TYPE_NAMES[t]) for t in ASSET_TYPES]
        self.fields["countries"].choices = [(c, c) for c in self.country_codes]
        excluded_types = set(self.instance.excluded_asset_types or [])
        excluded_countries = set(self.instance.excluded_countries or [])
        self.initial.setdefault("asset_types", [t for t in ASSET_TYPES if t not in excluded_types])
        self.initial.setdefault("countries", [c for c in self.country_codes if c not in excluded_countries])

    def clean_asset_types(self):
        # A disabled checkbox isn't submitted: call money is added back here.
        return sorted(set(self.cleaned_data["asset_types"]) | {engine.CALL_MONEY})

    def save(self, commit=True):
        from planner.universe import ASSET_TYPES

        obj = super().save(commit=False)
        chosen_types = set(self.cleaned_data["asset_types"])
        obj.excluded_asset_types = [t for t in ASSET_TYPES if t not in chosen_types]
        chosen = set(self.cleaned_data["countries"])
        # Exclusions of countries that aren't in today's data are kept (they may come back later).
        kept = [c for c in (obj.excluded_countries or []) if c not in self.country_codes]
        obj.excluded_countries = sorted(set(kept) | {c for c in self.country_codes if c not in chosen})
        obj.universe_saved_at = clock.now()
        if commit:
            obj.save()
        return obj


class TaxProfileForm(forms.ModelForm):
    class Meta:
        model = TaxProfile
        fields = ["allowance", "used_elsewhere", "mode", "personal_rate", "church_tax", "files_tax_return"]
        widgets = {"mode": forms.RadioSelect}


class BrokerAccountForm(forms.Form):
    """One row per broker: do I have an account there, and which exemption order is set."""

    has_account = forms.BooleanField(required=False)
    current_fsa = forms.DecimalField(required=False, min_value=0, max_digits=7, decimal_places=2)


YIELD = dict(max_digits=7, decimal_places=4, min_value=-2, max_value=15)


class CurveForm(forms.Form):
    """The user's yield curve (plan §5.5): overnight rate + one yield per tenor, or a parallel shift."""

    shift_bp = forms.IntegerField(label=_("Shift all by (bp)"), required=False, min_value=-500, max_value=500,
                                  help_text=_("Basis points: 100 bp = 1 percentage point. Negative moves the curve down."))

    def __init__(self, *args, rows=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.rows = list(rows)
        for r in self.rows:
            self.fields[r["key"]] = forms.DecimalField(
                label=r["label"], required=True, initial=f"{r['mine']:.2f}" if r["mine"] is not None else None,
                error_messages={"min_value": _("At least −2 %%."), "max_value": _("At most 15 %%.")}, **YIELD,
                widget=forms.NumberInput(attrs={"step": "0.01", "inputmode": "decimal"}))

    def bound_rows(self):
        return [(r, self[r["key"]]) for r in self.rows]

    def curve(self):
        """{short_rate, points} from the cleaned values, with the shift applied."""
        shift = (self.cleaned_data.get("shift_bp") or 0) / 100
        short = float(self.cleaned_data["short"]) + shift
        points = [[float(r["label"].split()[0]), float(self.cleaned_data[r["key"]]) + shift]
                  for r in self.rows if r["key"] != "short"]
        return {"short_rate": round(short, 4), "points": [[t, round(y, 4)] for t, y in points]}


class HoldingForm(forms.ModelForm):
    """An investment the user made: from a proposal ("I did this") or entered by hand."""

    payout = forms.DecimalField(label=_("Expected payout at maturity (€)"), required=False, min_value=0, max_digits=12,
                                decimal_places=2,
                                help_text=_("Principal plus interest you get back, before tax. Leave empty to compute "
                                            "it from the rate (annual compounding)."))

    class Meta:
        model = Holding
        fields = ["goal", "type", "name", "issuer", "account", "amount", "rate_pa", "start", "maturity", "payout",
                  "tax_auto"]
        widgets = {"start": DATE, "maturity": DATE}
        labels = {"goal": _("For which goal"), "type": _("Type"), "issuer": _("Issuer")}

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None and self.instance.user_id is None:
            self.instance.user = user  # so the model's checks (e.g. the limit per user) see the owner
        self.fields["goal"].queryset = Goal.objects.filter(user=user, status=Goal.Status.ACTIVE)
        self.fields["goal"].required = False
        self.fields["goal"].empty_label = _("No goal (free money)")

    def clean(self):
        data = super().clean()
        if data.get("payout") in (None, "") and data.get("amount") and data.get("rate_pa") is not None \
                and data.get("start") and data.get("maturity"):
            from planner.tracking import expected_payout

            data["payout"] = expected_payout(data["amount"], data["rate_pa"], data["start"], data["maturity"])
            self.instance.payout = data["payout"]
        return data


class SettleForm(forms.Form):
    """Confirm an amount and a date (a past planned payment, a payout at maturity, a goal's money used)."""

    amount = forms.DecimalField(min_value=0, max_digits=12, decimal_places=2)
    date = forms.DateField(widget=DATE)


SHAPE_CHOICES = [("policy", _("ECB-style")), ("parallel", _("Parallel (all maturities)"))]
SCENARIO_EVENTS = 6  # rows for moves (enough for the next ECB meetings); plus one optional curve change


class ScenarioForm(forms.Form):
    """A rate scenario ("Interest rate risk"): up to six moves on absolute dates, one optional change of the whole
    curve from a date (bp per maturity), and how far bank rates follow (pass-through)."""

    beta_term = forms.DecimalField(
        label=_("Fixed deposits follow by"), min_value=0, max_value=1, max_digits=3, decimal_places=2,
        help_text=_("Share of a move that new fixed-deposit offers pass on. Bundesbank data 2022–25: about 0.7–0.9."))
    beta_call = forms.DecimalField(
        label=_("Call money follows by"), min_value=0, max_value=1, max_digits=3, decimal_places=2,
        help_text=_("Assumption: the average bank passed on only about 0.1, the best offers more. No data on best offers."))
    curve_date = forms.DateField(label=_("Curve change from"), required=False, widget=DATE)

    def __init__(self, *args, tenors=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.today = clock.today()
        for i in range(SCENARIO_EVENTS):
            self.fields[f"e{i}_date"] = forms.DateField(label=_("Date"), required=False, widget=DATE)
            self.fields[f"e{i}_bp"] = forms.IntegerField(
                label=_("Change (bp)"), required=False, min_value=-500, max_value=500,
                widget=forms.NumberInput(attrs={"step": "5", "inputmode": "numeric"}))
            self.fields[f"e{i}_shape"] = forms.ChoiceField(label=_("Shape"), choices=SHAPE_CHOICES, initial="policy",
                                                           required=False)
        self.tenors = list(tenors)  # [(key, years, label)]
        for key, _years, label in self.tenors:
            self.fields[f"c_{key}"] = forms.IntegerField(
                label=label, required=False, min_value=-500, max_value=500,
                widget=forms.NumberInput(attrs={"step": "5", "inputmode": "numeric", "placeholder": "0"}))

    def rows(self):
        return [(self[f"e{i}_date"], self[f"e{i}_bp"], self[f"e{i}_shape"]) for i in range(SCENARIO_EVENTS)]

    def curve_fields(self):
        return [(label, self[f"c_{key}"]) for key, _years, label in self.tenors]

    def _check_date(self, d, field):
        if d <= self.today:
            self.add_error(field, _("Pick a date after today: moves up to today are in the current data."))
        elif d > self.today.replace(year=self.today.year + 10):
            self.add_error(field, _("At most 10 years ahead."))

    def clean(self):
        data = super().clean()
        for i in range(SCENARIO_EVENTS):
            d, bp = data.get(f"e{i}_date"), data.get(f"e{i}_bp")
            if d and bp is None:
                self.add_error(f"e{i}_bp", _("Enter the change in basis points."))
            elif bp and not d:
                self.add_error(f"e{i}_date", _("Enter the date of this move."))
            elif d:
                self._check_date(d, f"e{i}_date")
        deltas = [data.get(f"c_{key}") for key, _y, _l in self.tenors]
        if any(deltas) and not data.get("curve_date"):
            self.add_error("curve_date", _("Enter the date from which the changed curve holds."))
        elif data.get("curve_date"):
            self._check_date(data["curve_date"], "curve_date")
        return data

    def scenario(self):
        """The JSON stored in LadderSettings.rate_scenario (not applied yet)."""
        d = self.cleaned_data
        events = [{"date": d[f"e{i}_date"].isoformat(), "shape": d[f"e{i}_shape"] or "policy", "bp": d[f"e{i}_bp"]}
                  for i in range(SCENARIO_EVENTS) if d.get(f"e{i}_date") and d.get(f"e{i}_bp")]
        deltas = [[years, d.get(f"c_{key}") or 0] for key, years, _l in self.tenors]
        if d.get("curve_date") and any(b for _, b in deltas):
            events.append({"date": d["curve_date"].isoformat(), "shape": "curve", "deltas": deltas})
        events.sort(key=lambda e: e["date"])
        return {"events": events, "beta_term": float(d["beta_term"]), "beta_call": float(d["beta_call"]),
                "applied": False}

    @staticmethod
    def initial_from(data, tenors):
        data = data or {}
        out = {"beta_term": data.get("beta_term", curves.BETA_TERM_DEFAULT),
               "beta_call": data.get("beta_call", curves.BETA_CALL_DEFAULT)}
        moves = [e for e in data.get("events", []) if e.get("shape") != "curve"]
        for i, e in enumerate(moves[:SCENARIO_EVENTS]):
            out.update({f"e{i}_date": e["date"], f"e{i}_bp": e.get("bp"), f"e{i}_shape": e.get("shape", "policy")})
        curve = next((e for e in data.get("events", []) if e.get("shape") == "curve"), None)
        if curve:
            out["curve_date"] = curve["date"]
            by_t = {float(t): b for t, b in curve.get("deltas", [])}
            for key, years, _l in tenors:
                out[f"c_{key}"] = by_t.get(float(years)) or None
        return out
