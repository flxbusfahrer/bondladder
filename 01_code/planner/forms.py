from django import forms

from planner.models import Budget, Goal, GoalBrief, PlannedCashflow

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
        fields = ["label", "direction", "amount", "date"]
        widgets = {"date": DATE, "label": forms.TextInput(attrs={"placeholder": "e.g. Christmas bonus"})}
