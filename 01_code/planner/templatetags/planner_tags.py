from django import template

from planner.models import Goal

register = template.Library()


TYPE_LABELS = {
    "call_money": "Call money", "fixed_deposit": "Fixed deposit", "bund": "Bund",
    "tm_etf": "Target-maturity ETF", "mm_etf": "Money-market ETF", None: "Current account",
}
BADGE_CLASS = {"new": "warn", "tax": "warn", "warn": "warn", "risk": "bad", "info": ""}


@register.filter
def liquidity_label(value):
    """Short liquidity name ("Locked"), translated at render time (the choice labels are lazy)."""
    labels = {v: str(label).split(" – ")[0] for v, label in Goal.Liquidity.choices}
    return labels.get(value, value)


@register.filter
def product_type(quote):
    return TYPE_LABELS.get(getattr(quote, "type", None), "")


@register.filter
def badge_class(kind):
    return BADGE_CLASS.get(kind, "")


@register.filter
def get(mapping, key):
    return mapping.get(key) if mapping else None


@register.filter
def eur(value, digits=0):
    """€1,234 / −€69 (minus before the euro sign)."""
    try:
        x = float(value)
    except (TypeError, ValueError):
        return value
    text = f"€{abs(x):,.{int(digits)}f}"
    return ("−" if x < -0.005 else "") + text


@register.filter
def signed_eur(value):
    """+€1,234 / −€69 / €0 for changes (localized digits; minus before the euro sign)."""
    from django.template.defaultfilters import floatformat
    try:
        x = float(value)
    except (TypeError, ValueError):
        return value
    sign = "+" if x >= 0.5 else "−" if x <= -0.5 else ""
    return f"{sign}€{floatformat(abs(x), '0g')}"


@register.filter
def abs_value(value):
    try:
        return abs(value)
    except TypeError:
        return value


@register.filter
def source_label(key):
    """Name of a money source in the plan (engine keys capital/savings/held, or a planned payment's label)."""
    from django.utils.translation import gettext as _

    names = {"capital": _("money available now"), "savings": _("monthly savings"), "Already invested": _("already invested")}
    return names.get(key, key)
