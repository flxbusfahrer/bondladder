"""Builds the committed demo subset from the local full data (plan §5).

Reads (local only, git-ignored): <snapshot>/fixed_deposits.csv, <snapshot>/call_money.csv,
raw/etf_universe_<date>.csv and raw/issuers/<date>/amundi_factsheets.json.
Writes (committed): <snapshot>/demo_fixed_deposits.csv, demo_call_money.csv and etfs.csv.

Deterministic: same input, same output. The ETF eligibility flags are recomputed from the
data every time (no hand edits) and carry the snapshot date.
"""
import csv
import json
from collections import defaultdict
from datetime import date

from django.core.management.base import BaseCommand, CommandError

from products import eligibility as rules
from products.loader import PRODUCTS_DIR, latest_dir, read_csv

TOP_PER_TERM = 4
ETF_FIELDS = [
    "product_id", "product_type", "issuer", "product_name", "isin", "fund_id", "maturity_date", "income_treatment",
    "replication", "ter_pa", "yield_pa", "yield_basis", "yield_as_of", "avg_rating", "modified_duration",
    "xetra_ticker", "eligible", "eligibility_reason", "eligibility_as_of", "source", "source_url",
]
ISSUER_URLS = {
    "Amundi": "https://www.amundietf.de/de/privatanleger",
    "iShares": "https://www.ishares.com/de/privatanleger/de",
}


def num(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def good_deposit(row):
    return rules.at_least(row["country_rating_sp"], "A-") and row["deposit_insurance"] and (num(row["min_amount"]) or 0) <= 5000


def pick_deposits(rows):
    """Per term: the best offers above the floor, the best with automatic tax deduction, and two below the
    floor (so the demo shows the filter working)."""
    by_term = defaultdict(list)
    for r in rows:
        by_term[r["term_months"]].append(r)
    keep = {}
    for term, items in by_term.items():
        items.sort(key=lambda r: (-(num(r["yield_pa"]) or 0), r["product_id"]))
        good = [r for r in items if good_deposit(r)]
        chosen = good[:TOP_PER_TERM] + [r for r in good if r["tax_withheld_automatically"] == "yes"][:2]
        chosen += [r for r in items if not rules.at_least(r["country_rating_sp"], "A-")][:2]
        keep.update({r["product_id"]: r for r in chosen})
    return sorted(keep.values(), key=lambda r: (int(r["term_months"] or 0), -(num(r["yield_pa"]) or 0), r["product_id"]))


def pick_call_money(rows):
    rows = sorted(rows, key=lambda r: (-(num(r["yield_pa"]) or 0), r["product_id"]))
    good = [r for r in rows if good_deposit(r)]
    promos = sorted((r for r in good if num(r["promo_yield_pa"])), key=lambda r: (-num(r["promo_yield_pa"]), r["product_id"]))
    chosen = good[:6] + [r for r in good if r["tax_withheld_automatically"] == "yes"][:3] + promos[:3]
    chosen += [r for r in rows if not rules.at_least(r["country_rating_sp"], "A-")][:2]
    return list({r["product_id"]: r for r in chosen}.values())


def maturity(row):
    year = int(row["target_maturity_year"])
    return date(year, 9, 30) if "Sept" in row["name"] else date(year, 12, 31)


def etf_row(row, factsheets, as_of):
    category = row["etf_category"]
    isin = row["isin"]
    fs = factsheets.get(isin, {})
    gov = num(row["government_share_pct"])
    buckets = [num(row[f"rating_{k}_pct"]) or 0 for k in ("aaa", "aa", "a", "bbb", "below_bbb")]
    has_buckets = any(buckets)
    avg = fs.get("avg_rating") or (rules.average_from_buckets(*buckets) if has_buckets else "")
    ytm = num(row["ytm_pct"])
    if category == "money_market":
        ok, reason = rules.mm_etf_eligibility(isin=isin, currency=row["currency"], exchanges=row["exchanges"])
        kind, mat, basis, ytm = "mm_etf", "", "estr_linked", None
    else:
        government = (gov or 0) >= 50 or "Govern" in row["name"]
        if not government:
            ok, reason = False, "corporate bonds (credit risk, excluded by concept)"
            if row["currency"] != "EUR":
                reason = "not a EUR fund; corporate bonds"
        else:
            ok, reason = rules.tm_etf_eligibility(
                government_share=gov, currency=row["currency"], ytm=ytm, avg_rating=avg,
                bbb_or_below=(buckets[3] + buckets[4]) if has_buckets else None, exchanges=row["exchanges"],
            )
        kind, mat, basis = "tm_etf", maturity(row).isoformat(), "ytm_issuer"
    return {
        "product_id": f"etf-{isin}", "product_type": kind, "issuer": row["issuer"], "product_name": row["name"],
        "isin": isin, "fund_id": rules.fund_id(row["name"]), "maturity_date": mat,
        "income_treatment": row["income_treatment"], "replication": row["replication"], "ter_pa": row["ter_pa"],
        "yield_pa": "" if ytm is None else f"{ytm:g}", "yield_basis": basis,
        "yield_as_of": row["ytm_as_of"] if ytm is not None else "", "avg_rating": avg,
        "modified_duration": fs.get("modified_duration") or "", "xetra_ticker": row["xetra_ticker"],
        "eligible": "yes" if ok else "no", "eligibility_reason": reason, "eligibility_as_of": as_of,
        "source": row["ytm_source"] or "issuer documents", "source_url": ISSUER_URLS.get(row["issuer"], ""),
    }


def build_etfs(universe, factsheets, as_of):
    rows = [r for r in universe if r["etf_category"] in ("target_maturity", "money_market")]
    out = [etf_row(r, factsheets, as_of) for r in rows]
    return sorted(out, key=lambda r: (r["product_type"], r["maturity_date"], r["isin"]))


def write(path, rows, fields):
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


class Command(BaseCommand):
    help = "Build the committed demo product subset from the local full data."

    def handle(self, *args, **options):
        folder = latest_dir()
        raw = PRODUCTS_DIR / "raw"
        universe_path = raw / f"etf_universe_{folder.name}.csv"
        factsheet_path = raw / "issuers" / folder.name / "amundi_factsheets.json"
        needed = [folder / "fixed_deposits.csv", folder / "call_money.csv", universe_path, factsheet_path]
        missing = [str(p) for p in needed if not p.exists()]
        if missing:
            raise CommandError("Local full data missing (it is not in git): " + ", ".join(missing))

        deposits = read_csv(folder / "fixed_deposits.csv")
        call_money = read_csv(folder / "call_money.csv")
        factsheets = {k: v for k, v in json.loads(factsheet_path.read_text()).items() if "error" not in v}
        etfs = build_etfs(read_csv(universe_path), factsheets, folder.name)

        write(folder / "demo_fixed_deposits.csv", pick_deposits(deposits), list(deposits[0].keys()))
        write(folder / "demo_call_money.csv", pick_call_money(call_money), list(call_money[0].keys()))
        write(folder / "etfs.csv", etfs, ETF_FIELDS)
        eligible = sum(r["eligible"] == "yes" for r in etfs)
        self.stdout.write(self.style.SUCCESS(
            f"Wrote demo subset to {folder.name}/ ({eligible} of {len(etfs)} ETFs eligible)."
        ))
