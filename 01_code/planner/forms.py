from django import forms

from planner.models import Budget, Goal, GoalBrief, LadderSettings, PlannedCashflow, TaxProfile

DATE = forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")


class GoalForm(forms.ModelForm):
    class Meta:
        model = Goal
        fields = ["name", "amount", "target_date", "earliest_date", "liquidity", "priority"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "e.g. Master's degree"}),
            "target_date": DATE,
            "earliest_date": DATE,
            "liquidity": forms.RadioSelect,
        }


class BriefForm(forms.ModelForm):
    class Meta:
        model = GoalBrief
        fields = ["text"]
        labels = {"text": "Describe what you're saving for"}
        widgets = {
            "text": forms.Textarea(attrs={
                "rows": 7,
                "placeholder": "e.g. I want to start my Master's in autumn 2028 and need about €8,000 by then. "
                               "I'd also like a used car around 2030 and always keep €2,000 for emergencies.",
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
        widgets = {"date": DATE, "label": forms.TextInput(attrs={"placeholder": "e.g. Christmas bonus"})}


class LadderSettingsForm(forms.ModelForm):
    class Meta:
        model = LadderSettings
        fields = ["min_rating", "min_rung", "new_account_hurdle", "max_accounts", "share_class"]


class TaxProfileForm(forms.ModelForm):
    class Meta:
        model = TaxProfile
        fields = ["allowance", "used_elsewhere", "mode", "personal_rate", "church_tax", "files_tax_return"]
        widgets = {"mode": forms.RadioSelect}


class BrokerAccountForm(forms.Form):
    """One row per broker: do I have an account there, and which exemption order is set."""

    has_account = forms.BooleanField(required=False)
    current_fsa = forms.DecimalField(required=False, min_value=0, max_digits=7, decimal_places=2)
