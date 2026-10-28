"""ETF eligibility rules (plan §3a). Pure Python, used by the demo-subset builder and its tests.

Ratings use the S&P notch scale: AAA = 1, AA+ = 2, ... BBB- = 10, BB+ = 11, ...
"""
import re

NOTCHES = ["AAA", "AA+", "AA", "AA-", "A+", "A", "A-", "BBB+", "BBB", "BBB-", "BB+", "BB", "BB-", "B+", "B", "B-"]
MIN_GOV_SHARE = 90.0
MAX_BBB_OR_BELOW = 25.0
MIN_AVG_RATING = "A-"
# Retail brokers in Germany trade on German venues; a fund listed only abroad may not be buyable there.
GERMAN_VENUES = ("XETRA", "Börse Frankfurt", "gettex", "Tradegate", "Börse Stuttgart", "Börse München")
# Money-market products that are not plain exchange-traded UCITS ETFs for German retail accounts.
EXCLUDED_MM = {
    "IE0004L7EQG2": "money-market fund, not verified as exchange-traded ETF",
    "FR0013346681": "French PEA wrapper fund",
    "IE000I4R3252": "French PEA wrapper fund",
}


def notch(rating):
    """Notch number of an S&P-style rating, or None if unknown."""
    rating = (rating or "").strip().upper()
    return NOTCHES.index(rating) + 1 if rating in NOTCHES else None


def at_least(rating, floor):
    n, f = notch(rating), notch(floor)
    return n is not None and f is not None and n <= f


def average_from_buckets(aaa, aa, a, bbb, below):
    """Weighted average rating from coarse buckets (bucket middles: AAA, AA, A, BBB, BB)."""
    weights = [(aaa, 1), (aa, 3), (a, 6), (bbb, 9), (below, 12)]
    total = sum(w for w, _ in weights)
    if not total:
        return ""
    return NOTCHES[round(sum(w * n for w, n in weights) / total) - 1]


def german_listing(exchanges):
    return any(v.lower() in (exchanges or "").lower() for v in GERMAN_VENUES)


def tm_etf_eligibility(*, government_share, currency, ytm, avg_rating, bbb_or_below, exchanges):
    """Government target-maturity ETF rule. Returns (eligible, reason)."""
    if currency != "EUR":
        return False, "not a EUR fund"
    if government_share is None or government_share < MIN_GOV_SHARE:
        return False, f"government share below {MIN_GOV_SHARE:.0f} %"
    if ytm is None:
        return False, "no published issuer yield to maturity"
    if not at_least(avg_rating, MIN_AVG_RATING):
        return False, f"average rating {avg_rating or 'unknown'} below {MIN_AVG_RATING}"
    if bbb_or_below is None or bbb_or_below > MAX_BBB_OR_BELOW:
        return False, f"share rated BBB or below above {MAX_BBB_OR_BELOW:.0f} %"
    if not german_listing(exchanges):
        return False, "not listed on a German exchange (per listing data)"
    return True, f"government ≥ {MIN_GOV_SHARE:.0f} %, average {avg_rating}, BBB or below ≤ {MAX_BBB_OR_BELOW:.0f} %"


def mm_etf_eligibility(*, isin, currency, exchanges):
    """Money-market ETF rule. Synthetic funds are allowed (badge); no rating rule (collateral basket)."""
    if isin in EXCLUDED_MM:
        return False, EXCLUDED_MM[isin]
    if currency != "EUR":
        return False, "not a EUR fund"
    if not german_listing(exchanges):
        return False, "not listed on a German exchange (per listing data)"
    return True, "EUR money-market ETF, €STR-linked"


SHARE_CLASS_WORDS = re.compile(r"\b(acc|dist|capitalisation|distribution|\(acc\)|\(dist\)|eur)\b", re.I)


def fund_id(name):
    """Groups share classes of one fund: the name without share-class words."""
    cleaned = SHARE_CLASS_WORDS.sub("", name.replace("(Acc)", "").replace("(Dist)", ""))
    return re.sub(r"[^a-z0-9]+", "-", cleaned.lower()).strip("-")
