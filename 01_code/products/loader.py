"""Loads the newest product snapshot from 03_input/products/<date>/ into the database.

Uses the full local deposit scrapes if present (git-ignored), otherwise the committed demo subset.
Idempotent: an unchanged set of files (same hash) is not loaded twice.
"""
import csv
import hashlib
import io
import re
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from django.conf import settings
from django.db import transaction

from planner import engine
from products.models import Broker, Product, Snapshot, YieldCurve

PRODUCTS_DIR = Path(settings.BASE_DIR).parent / "03_input" / "products"
SNAPSHOT_DIR = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MAX_ROW_CHANGE = 0.30  # block a snapshot whose row count changes by more than 30 %
YIELD_RANGE = (Decimal("-2"), Decimal("10"))
FREQUENCY = {"annual": 1, "quarterly": 4, "monthly": 12, "365": 12, "2": 2, "none (zero coupon)": 1, "": 1}
CUSTOMERS = {"alle Kunden": "all", "Neukunden": "new", "Neues Geld": "new_money", "": "all"}


class SnapshotError(Exception):
    pass


def latest_dir(base=None):
    base = Path(base or PRODUCTS_DIR)
    dirs = sorted(p for p in base.iterdir() if p.is_dir() and SNAPSHOT_DIR.match(p.name)) if base.exists() else []
    if not dirs:
        raise SnapshotError(f"No snapshot folder (YYYY-MM-DD) in {base}")
    return dirs[-1]


def source_files(folder, demo_only=False):
    """Which files make up the snapshot. Full scrapes win over the demo subset, unless demo_only (hosted demo:
    the full third-party scrapes are for local use only)."""
    full = not demo_only and (folder / "fixed_deposits.csv").exists() and (folder / "call_money.csv").exists()
    files = {
        "deposits": folder / ("fixed_deposits.csv" if full else "demo_fixed_deposits.csv"),
        "call_money": folder / ("call_money.csv" if full else "demo_call_money.csv"),
        "bunds": folder / "bunds.csv",
        "etfs": folder / "etfs.csv",
        "brokers": folder / "brokers.csv",
        "estr": folder / "estr_ecb.csv",
        "curve": folder / "yield_curve_bundesbank.csv",
    }
    missing = [p.name for p in files.values() if not p.exists()]
    if missing:
        raise SnapshotError(f"Missing in {folder.name}: {', '.join(missing)}")
    # Optional: €STR swap curve (sample values) for the path of floating rates.
    if (folder / "swap_curve_estr_sample.csv").exists():
        files["swap"] = folder / "swap_curve_estr_sample.csv"
    return ("full" if full else "demo"), files


def isin_ok(isin):
    """ISIN format and check digit (Luhn over the letter-expanded digits)."""
    if not re.fullmatch(r"[A-Z]{2}[0-9A-Z]{9}[0-9]", isin or ""):
        return False
    digits = "".join(str(int(c, 36)) for c in isin[:-1])
    total = 0
    for i, d in enumerate(reversed(digits)):
        n = int(d) * (2 if i % 2 == 0 else 1)
        total += n // 10 + n % 10
    return (10 - total % 10) % 10 == int(isin[-1])


def dec(value):
    value = (value or "").strip()
    if not value:
        return None
    try:
        return Decimal(value)
    except InvalidOperation:
        return None


def day(value):
    value = (value or "").strip()
    return date.fromisoformat(value) if value else None


def tax_auto(value):
    value = (value or "").lower()
    return "yes" if value.startswith("yes") else "no" if value.startswith("no") else "unknown"


def read_csv(path):
    return list(csv.DictReader(io.StringIO(path.read_text(encoding="utf-8"))))


def product_fields(row, kind):
    """Map one CSV row (deposit/call money/Bund schema or etfs.csv schema) to Product fields."""
    if kind == "etf":
        return {
            "product_id": row["product_id"], "type": row["product_type"], "issuer": row["issuer"],
            "name": row["product_name"], "isin": row["isin"], "platform": "exchange",
            "yield_pa": dec(row["yield_pa"]), "yield_basis": row["yield_basis"], "yield_as_of": day(row["yield_as_of"]),
            "maturity_date": day(row["maturity_date"]), "payouts_per_year": 1,
            "accumulating": row["income_treatment"] == "accumulating", "min_amount": Decimal("1"),
            "tax_auto": "yes", "ter_pa": dec(row["ter_pa"]), "fund_id": row["fund_id"],
            "replication": row["replication"], "avg_rating": row["avg_rating"],
            "modified_duration": dec(row["modified_duration"]), "eligible": row["eligible"] == "yes",
            "eligibility_reason": row["eligibility_reason"], "source": row["source"],
            "source_url": row["source_url"], "source_status": "issuer",
        }
    limit = dec(row["deposit_insurance_limit"])
    max_amount = dec(row["max_amount"])
    return {
        "product_id": row["product_id"], "type": row["product_type"], "issuer": row["issuer"],
        "name": row["product_name"], "isin": row["isin"], "platform": row["platform"],
        "issuer_country": row["issuer_country"], "deposit_insurance": row["deposit_insurance"],
        # EU deposit guarantee: €100k per person and bank; higher figures in the source are not relied on.
        "insurance_limit": min(limit, Decimal("100000")) if limit else None,
        "country_rating": row["country_rating_sp"], "yield_pa": dec(row["yield_pa"]),
        "yield_basis": "ytm_market" if row["product_type"] == engine.BUND else "fixed",
        "yield_as_of": day(row["as_of"]), "coupon_pa": dec(row["coupon_pa"]), "price": dec(row["price"]),
        "term_months": int(row["term_months"]) if row["term_months"] else None,
        "maturity_date": day(row["maturity_date"]),
        "payouts_per_year": FREQUENCY.get(row["interest_frequency"], 1),
        "accumulating": row["income_treatment"].startswith("accumulating"),
        "min_amount": dec(row["min_amount"]) or Decimal("0"),
        "max_amount": max_amount if max_amount else None,
        "promo_yield_pa": dec(row["promo_yield_pa"]),
        "promo_months": int(row["promo_months"]) if row["promo_months"] else None,
        "promo_until": day(row.get("promo_until")),
        "target_customer": CUSTOMERS.get(row["target_customer"], "all"),
        "tax_auto": tax_auto(row["tax_withheld_automatically"]), "ter_pa": dec(row["ter_pa"]),
        "source": row["source"][:200], "source_url": row["source_url"], "source_status": row["source_status"],
    }


def validate(fields, as_of, seen):
    """Returns a reason string if the row must be skipped, else None."""
    if fields["product_id"] in seen:
        return "duplicate product_id"
    if fields["type"] not in dict(Product.Type.choices):
        return f"unknown type {fields['type']}"
    if fields["isin"] and not isin_ok(fields["isin"]):
        return "invalid ISIN"
    y = fields["yield_pa"]
    if y is not None and not YIELD_RANGE[0] <= y <= YIELD_RANGE[1]:
        return f"yield {y} outside {YIELD_RANGE[0]}…{YIELD_RANGE[1]} %"
    if fields["type"] != engine.MM_ETF and y is None:
        return "no yield"
    if fields["maturity_date"] and fields["maturity_date"] <= as_of:
        return "already matured"
    if fields["type"] == engine.BUND and (fields["price"] is None or fields["coupon_pa"] is None):
        return "Bund without price or coupon"
    return None


def files_hash(files):
    """Content hash over all files of a snapshot (identifies an unchanged set of files)."""
    digest = hashlib.sha256()
    for name in sorted(files):
        digest.update(name.encode() + files[name].read_bytes())
    return digest.hexdigest()


def folder_hash(folder):
    return files_hash(source_files(folder)[1])


def load_brokers(path, names=None):
    """Upsert brokers from the CSV. Brokers edited in the admin panel (locked) are left alone."""
    locked = set(Broker.objects.filter(locked=True).values_list("name", flat=True))
    for row in read_csv(path):
        if row["broker"] in locked or (names is not None and row["broker"] not in names):
            continue
        Broker.objects.update_or_create(name=row["broker"], defaults={
            "order_fee_fixed": dec(row["order_fee_fixed_eur"]) or 0, "order_fee_pct": dec(row["order_fee_pct"]) or 0,
            "order_fee_min": dec(row["order_fee_min_eur"]), "order_fee_max": dec(row["order_fee_max_eur"]),
            "order_fee_free_from": dec(row["order_fee_free_from_eur"]),
            "custody_fee_month": dec(row["custody_fee_eur_per_month"]) or 0,
            "min_bond_order": dec(row["min_bond_order_eur"]) or 0,
            "cash_rate": dec(row["cash_rate_pct"]) or 0, "cash_rate_cap": dec(row["cash_rate_cap_eur"]),
            "cash_payouts_per_year": {"monthly": 12, "quarterly": 4, "annual": 1}.get(row["cash_interest_frequency"], 12),
            "cash_tax_auto": row["cash_tax_auto"] != "no", "cash_insurance": row["cash_insurance"][:120],
            "verified": row["verified"] == "yes", "sample_fields": row["sample_fields"][:300],
            "notes": row["notes"][:300],
        })


@transaction.atomic
def load(base=None, force=False, demo_only=False):
    """Load the newest snapshot. Returns (snapshot, created)."""
    folder = latest_dir(base)
    kind, files = source_files(folder, demo_only=demo_only)
    content_hash = files_hash(files)

    existing = Snapshot.objects.filter(content_hash=content_hash).first()
    if existing and not force:
        load_brokers(files["brokers"])
        # A blocked snapshot stays blocked (row-count guard); the previous one keeps serving.
        if not existing.is_active and not existing.report.get("blocked"):
            Snapshot.objects.filter(is_active=True).update(is_active=False)
            existing.is_active = True
            existing.save(update_fields=["is_active"])
        return existing, False
    if existing:
        existing.delete()

    as_of = date.fromisoformat(folder.name)
    estr_rows = read_csv(files["estr"])
    curve = [[float(r["maturity_years"]), float(r.get("par_yield_pct") or r.get("zero_yield_pct"))]
             for r in read_csv(files["curve"])]
    snapshot = Snapshot.objects.create(
        as_of=as_of, kind=kind, content_hash=content_hash,
        estr=dec(estr_rows[-1]["estr_pct"]), estr_date=day(estr_rows[-1]["date"]),
    )
    # Yield curves (plan §5.4). Another country = another entry here (and its CSV in source_files).
    YieldCurve.objects.create(
        snapshot=snapshot, code="DE-GOV", country="DE", currency="EUR", name="German Federal securities (Bundesbank)",
        source="Deutsche Bundesbank: yields derived from the term structure of interest rates on listed Federal "
               "securities with annual coupon payments (BBSIS.D.I.ZAR.ZI…)",
        as_of=as_of, quote_type="par" if "par_yield_pct" in (read_csv(files["curve"]) or [{}])[0] else "zero",
        coupon_frequency=1, short_rate=snapshot.estr, short_rate_name="€STR", points=curve,
    )
    if "swap" in files:
        rows = read_csv(files["swap"])
        YieldCurve.objects.create(
            snapshot=snapshot, code="EUR-OIS", country="EU", currency="EUR", name="€STR swap curve (sample values)",
            source="Indicative €STR swap (OIS) mids from bluegamma.io, " + (rows[0]["date"] if rows else "") +
                   "; sample values, not licensed market data",
            as_of=day(rows[0]["date"]) if rows else as_of, quote_type="ois", coupon_frequency=1,
            short_rate=snapshot.estr, short_rate_name="€STR",
            points=[[float(r["maturity_years"]), float(r["rate_pct"])] for r in rows],
        )
    seen, skipped, products = set(), [], []
    for key, schema in (("deposits", "csv"), ("call_money", "csv"), ("bunds", "csv"), ("etfs", "etf")):
        for row in read_csv(files[key]):
            fields = product_fields(row, schema)
            reason = validate(fields, as_of, seen)
            if reason:
                skipped.append({"product_id": fields["product_id"], "reason": reason})
                continue
            seen.add(fields["product_id"])
            products.append(Product(snapshot=snapshot, **fields))
    Product.objects.bulk_create(products)

    previous = Snapshot.objects.filter(is_active=True, kind=kind).exclude(pk=snapshot.pk).first()
    jumps = []
    if previous:
        old_count = previous.row_count or 1
        if abs(len(products) - old_count) / old_count > MAX_ROW_CHANGE:
            snapshot.report = {"blocked": f"row count {old_count} → {len(products)} (> 30 % change)", "skipped": skipped}
            snapshot.row_count = len(products)
            snapshot.save()
            return snapshot, True  # stays inactive; previous snapshot keeps serving
        old = dict(previous.products.values_list("product_id", "yield_pa"))
        jumps = [p.product_id for p in products
                 if p.yield_pa is not None and old.get(p.product_id) is not None
                 and abs(p.yield_pa - old[p.product_id]) > 1]

    Snapshot.objects.filter(is_active=True).update(is_active=False)
    snapshot.row_count = len(products)
    snapshot.is_active = True
    snapshot.report = {"files": {k: v.name for k, v in files.items()}, "skipped": skipped, "review_yield_jumps": jumps}
    snapshot.save()
    # Older snapshots are derived data (recreated from the CSV files); keep the database small.
    Snapshot.objects.filter(is_active=False).exclude(pk=snapshot.pk).exclude(report__has_key="blocked").delete()
    load_brokers(files["brokers"])
    return snapshot, True


def active_snapshot():
    return Snapshot.objects.filter(is_active=True).first()
