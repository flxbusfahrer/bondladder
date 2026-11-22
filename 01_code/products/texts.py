"""Display texts for English data stored with the products (ETF eligibility reasons).

The reasons come from the dated input snapshot (03_input/products/<date>/etfs.csv, written by build_demo_products
from products.eligibility) and are stored as English text. They are translated when shown: each "; "-separated part
is matched against the known reasons below; anything unknown is shown as stored.
"""
import re

from core.texts import T, join_lazy

FIXED = {
    "not a EUR fund": T("not a EUR fund"),
    "no published issuer yield to maturity": T("no published issuer yield to maturity"),
    "not listed on a German exchange (per listing data)": T("not listed on a German exchange (per listing data)"),
    "EUR money-market ETF, €STR-linked": T("EUR money-market ETF, €STR-linked"),
    "money-market fund, not verified as exchange-traded ETF": T("money-market fund, not verified as exchange-traded ETF"),
    "French PEA wrapper fund": T("French PEA wrapper fund"),
    "corporate bonds (credit risk, excluded by concept)": T("corporate bonds (credit risk, excluded by concept)"),
    "corporate bonds": T("corporate bonds"),
}
PATTERNS = [
    (re.compile(r"government share below (?P<pct>\S+) %"),
     lambda p: T("government share below %(pct)s %%", **p)),
    (re.compile(r"average rating (?P<rating>\S+) below (?P<minimum>\S+)"),
     lambda p: T("average rating %(rating)s below %(minimum)s", **p)),
    (re.compile(r"share rated BBB or below above (?P<pct>\S+) %"),
     lambda p: T("share rated BBB or below above %(pct)s %%", **p)),
    (re.compile(r"government ≥ (?P<gov>\S+) %, average (?P<rating>\S+), BBB or below ≤ (?P<bbb>\S+) %"),
     lambda p: T("government ≥ %(gov)s %%, average %(rating)s, BBB or below ≤ %(bbb)s %%", **p)),
]


def _part(text):
    if text in FIXED:
        return FIXED[text]
    for pattern, build in PATTERNS:
        m = pattern.fullmatch(text)
        if m:
            return build(m.groupdict())
    return text


def reason_text(stored):
    """The stored English reason as a lazy text (translated when shown)."""
    if not stored:
        return ""
    parts = [_part(p) for p in stored.split("; ")]
    return parts[0] if len(parts) == 1 else join_lazy("; ", parts)
