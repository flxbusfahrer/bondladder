"""Forms of the admin panel. Every form lists its fields explicitly (never "__all__")."""
from django import forms
from django.contrib.auth.forms import UserCreationForm

from accounts.models import User
from products import loader
from products.models import Broker, Product

DATE = forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")

USER_FIELDS = ("username", "first_name", "last_name", "email", "role", "institution")
ROLE_HELP = "“Platform staff” is a label only; admin-panel access is granted outside the panel."


class UserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = USER_FIELDS + ("is_active",)
        help_texts = {"role": ROLE_HELP, "is_active": "Inactive users can't log in."}

    def __init__(self, *args, acting_user, **kwargs):
        super().__init__(*args, **kwargs)
        self.acting_user = acting_user

    def clean_is_active(self):
        active = self.cleaned_data["is_active"]
        if not active and self.instance.pk == self.acting_user.pk:
            raise forms.ValidationError("You can't deactivate your own account.")
        return active


class UserCreateForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = USER_FIELDS
        help_texts = {"role": ROLE_HELP}


# Fixed value sets the engine relies on (planner/optimizer.py, planner/valuation.py, products/loader.py).
YIELD_BASIS = [("fixed", "fixed"), ("ytm_market", "YTM at market price"), ("ytm_issuer", "YTM published by issuer"),
               ("estr_linked", "linked to €STR")]
TARGET_CUSTOMER = [("all", "all customers"), ("new", "new customers only"), ("new_money", "new money only")]
TAX_AUTO = [("yes", "yes"), ("no", "no (tax return needed)"), ("unknown", "unknown")]
RATE_BASIS = [("nominal", "nominal"), ("effective", "effective")]
DAY_COUNT = [("ACT/365", "ACT/365"), ("ACT/360", "ACT/360")]

PRODUCT_GROUPS = [
    ("Identity", ["product_id", "type", "issuer", "name", "isin", "platform"]),
    ("Yield & price", ["yield_pa", "yield_basis", "yield_as_of", "coupon_pa", "price", "promo_yield_pa", "promo_months", "promo_until"]),
    ("Term & payouts", ["term_months", "maturity_date", "payouts_per_year", "rate_basis", "day_count", "accumulating",
                        "min_amount", "max_amount", "target_customer", "tax_auto"]),
    ("Deposit protection", ["issuer_country", "deposit_insurance", "insurance_limit", "country_rating"]),
    ("ETF", ["ter_pa", "fund_id", "replication", "avg_rating", "modified_duration"]),
    ("Eligibility", ["eligible", "eligibility_reason"]),
    ("Source", ["source", "source_url", "source_status"]),
]

# Which field a reason from loader.validate() belongs to.
REASON_FIELD = {"duplicate": "product_id", "unknown type": "type", "invalid ISIN": "isin", "yield ": "yield_pa",
                "no yield": "yield_pa", "already matured": "maturity_date", "Bund without": "price"}


class GroupedForm(forms.ModelForm):
    groups = []

    def fieldsets(self):
        return [(title, [self[name] for name in names]) for title, names in self.groups]


class ProductForm(GroupedForm):
    groups = PRODUCT_GROUPS
    yield_basis = forms.ChoiceField(choices=YIELD_BASIS, initial="fixed")
    target_customer = forms.ChoiceField(choices=TARGET_CUSTOMER, initial="all")
    tax_auto = forms.ChoiceField(choices=TAX_AUTO, initial="unknown", label="Tax withheld automatically")
    rate_basis = forms.ChoiceField(choices=RATE_BASIS, initial="nominal")
    day_count = forms.ChoiceField(choices=DAY_COUNT, initial="ACT/365")

    class Meta:
        model = Product
        fields = [name for _, names in PRODUCT_GROUPS for name in names]
        widgets = {"yield_as_of": DATE, "maturity_date": DATE, "promo_until": DATE}

    def __init__(self, *args, snapshot, **kwargs):
        super().__init__(*args, **kwargs)
        self.snapshot = snapshot
        self.instance.snapshot = snapshot  # fixed; not a form field

    def clean(self):
        data = super().clean()
        if self.errors:
            return data
        others = Product.objects.filter(snapshot=self.snapshot).exclude(pk=self.instance.pk)
        seen = set(others.values_list("product_id", flat=True))
        # Same rules as the CSV import, so panel edits can't create rows the import would reject.
        reason = loader.validate(data, self.snapshot.as_of, seen)
        if reason:
            field = next((f for key, f in REASON_FIELD.items() if reason.startswith(key)), None)
            self.add_error(field, reason)
        return data


BROKER_GROUPS = [
    ("Broker", ["name", "verified", "sample_fields", "notes"]),
    ("Order fees", ["order_fee_fixed", "order_fee_pct", "order_fee_min", "order_fee_max", "order_fee_free_from",
                    "min_bond_order", "custody_fee_month"]),
    ("Interest on cash", ["cash_rate", "cash_rate_cap", "cash_payouts_per_year", "cash_tax_auto", "cash_insurance"]),
]


class BrokerForm(GroupedForm):
    groups = BROKER_GROUPS

    class Meta:
        model = Broker
        fields = [name for _, names in BROKER_GROUPS for name in names]
