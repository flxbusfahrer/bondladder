from django import template

from planner.models import Goal

register = template.Library()

LIQUIDITY = {value: label.split(" – ")[0] for value, label in Goal.Liquidity.choices}
TYPE_LABELS = {
    "call_money": "Call money", "fixed_deposit": "Fixed deposit", "bund": "Bund",
    "tm_etf": "Target-maturity ETF", "mm_etf": "Money-market ETF", None: "Current account",
}
BADGE_CLASS = {"new": "warn", "tax": "warn", "warn": "warn", "risk": "bad", "info": ""}


@register.filter
def liquidity_label(value):
    return LIQUIDITY.get(value, value)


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
