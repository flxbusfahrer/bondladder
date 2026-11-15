from django import forms
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from planner import engine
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
