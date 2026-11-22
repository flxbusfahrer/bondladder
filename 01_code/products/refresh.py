"""Refresh of the official data: Bund prices and yields, the Bundesbank yield curve and €STR (plan §4, step 4d).

    python manage.py refresh_bunds            # fetch, write 03_input/products/<today>/, load it
    Admin panel → Product data → "Update Bunds & yield curve" does the same.

Sources (official, free to use with attribution):
- Bund reference prices and yields: Deutsche Bundesbank, monthly XLSX with one sheet per trading day, linked from the
  "Kurse und Renditen" page (the link can't be derived from the date, so it is read from the page).
- Security type (Bundesanleihe, Bundesobligation, …): Finanzagentur list of outstanding Federal securities (XLSX).
- Yield curve: Bundesbank SDMX API, daily yields on listed Federal securities with annual coupons, 1–10 years.
- €STR: ECB Data Portal API.

Everything is downloaded and checked first; only then a new snapshot folder is written (via a temporary folder that is
renamed at the end). Deposits, call money, ETFs, brokers and the €STR swap curve are copied from the newest folder:
they have no official source (see SOURCES.md). The folder is named after today's date, so the snapshot counts as
of today. Then products.loader.load() activates it, with its own guards (row-count change, yield jumps).
"""
import csv
import io
import json
import re
import shutil
from datetime import date, datetime
from pathlib import Path

from django.utils import timezone

from products import fetch as net
from products import loader

BBK_LISTING = "https://www.bundesbank.de/de/service/bundeswertpapiere/kurse-und-renditen"
BBK_FILE = re.compile(r'href="(/resource/blob/\d+/[0-9a-f]{32}/[0-9A-F]{32}/(\d{4})-(\d{2})-excel-data\.xlsx)"')
FA_LIST = ("https://www.deutsche-finanzagentur.de/fileadmin/user_upload/Institutionelle-investoren/berichtswesen/"
           "einzelaufstellung_dt.xlsx")
SDMX = "https://api.statistiken.bundesbank.de/rest/data/BBSIS/"
CURVE_KEY = "D.I.ZAR.ZI.EUR.S1311.B.A604.R{:02d}XX.R.A.A._Z._Z.A"
ESTR = "https://data-api.ecb.europa.eu/service/data/EST/B.EU000A2X2A25.WT"
REFRESHED = ("bunds.csv", "yield_curve_bundesbank.csv", "estr_ecb.csv")
XLSX_MAX_BYTES = 10_000_000
MIN_BUNDS = 50  # 77 on 28 Oct 2026
MIN_OVERLAP = 0.7  # share of the previous snapshot's Bunds that must still be there
MAX_AGE_DAYS = 10
PRICE_RANGE = (20.0, 200.0)  # long low-coupon Bunds trade around 40 (0 % 2050: ~42 in Nov 2026)
ISIN = re.compile(r"^DE[0-9A-Z]{10}$")

BUND_COLUMNS = [
    "product_id", "product_type", "issuer", "product_name", "isin", "platform", "issuer_country",
    "deposit_insurance", "deposit_insurance_limit", "deposit_insurance_currency", "country_rating_sp", "yield_pa",
    "coupon_pa", "price", "term_months", "maturity_date", "interest_frequency", "income_treatment", "min_amount",
    "max_amount", "promo_yield_pa", "promo_months", "promo_until", "target_customer", "tax_withheld_automatically",
    "ter_pa", "fees", "early_exit", "asset_class", "source", "source_url", "source_status", "as_of", "notes",
]
BUND_CONSTANTS = {
    "product_type": "bund", "issuer": "Bundesrepublik Deutschland", "platform": "exchange (via broker)",
    "issuer_country": "DE", "deposit_insurance": "none (sovereign bond)", "country_rating_sp": "AAA",
    "income_treatment": "distributing", "min_amount": "0.01", "tax_withheld_automatically": "yes (German custodian)",
    "ter_pa": "0", "early_exit": "sell at market price", "asset_class": "government bond",
    "source": "Deutsche Bundesbank reference prices; Finanzagentur master data", "source_url": BBK_LISTING,
    "source_status": "official", "notes": "min amount: smallest denomination EUR 0.01; brokers may require more",
}


class RefreshError(Exception):
    """The refresh was stopped; nothing was written (message for the admin panel / command line)."""


def number(value):
    """2 → "2", 0.25 → "0.25" (as in the committed CSV files)."""
    text = f"{float(value):.6f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def read_xlsx(data):
    """A downloaded workbook, after the zip-bomb check of the bank import (planner.statements.parsing)."""
    from openpyxl import load_workbook

    from planner.statements.parsing import StatementError, check_zip

    try:
        check_zip(data)
    except StatementError as exc:
        raise RefreshError(f"Rejected XLSX file: {exc}") from exc
    try:
        return load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    except Exception as exc:  # openpyxl raises many types for broken files
        raise RefreshError(f"Unreadable XLSX file: {exc}") from exc


# --- Bunds ---------------------------------------------------------------------------------------

def latest_price_file(listing_html):
    """URL of the newest monthly 'JJJJ-MM-excel-data.xlsx' linked from the Bundesbank page."""
    links = sorted({(int(y), int(m), href) for href, y, m in BBK_FILE.findall(listing_html)})
    if not links:
        raise RefreshError("No price file (…-excel-data.xlsx) found on the Bundesbank page; its layout may have changed.")
    return "https://www.bundesbank.de" + links[-1][2]


def header_index(cells, names):
    """Column index of each header (matched by prefix, ignoring line breaks)."""
    clean = [" ".join(str(c or "").split()) for c in cells]
    out = {}
    for key, prefix, exclude in names:
        for i, c in enumerate(clean):
            if c.startswith(prefix) and not (exclude and c.startswith(exclude)):
                out[key] = i
                break
        else:
            raise RefreshError(f"Column “{prefix}” not found; the file layout may have changed.")
    return out


BBK_HEADERS = [("isin", "ISIN", None), ("coupon", "Kupon", None), ("name", "Bezeichnung", None),
               ("maturity", "Fälligkeit", None), ("price", "Kurs", "Kurs plus"), ("yield", "Rendite", None)]


def parse_prices(workbook):
    """(trading day, [{isin, coupon, name, maturity, price, yield}]) from the newest sheet (one sheet per day)."""
    days = {}
    for name in workbook.sheetnames:
        try:
            days[datetime.strptime(name.strip(), "%d.%m.%Y").date()] = name
        except ValueError:
            continue
    if not days:
        raise RefreshError("The price file has no sheet named after a trading day (DD.MM.YYYY).")
    day = max(days)
    rows = list(workbook[days[day]].iter_rows(max_col=20, max_row=400, values_only=True))
    head = next((i for i, r in enumerate(rows[:15]) if r and str(r[0] or "").strip() == "ISIN"), None)
    if head is None:
        raise RefreshError("No header row starting with “ISIN” in the price file.")
    col = header_index(rows[head], BBK_HEADERS)
    out = []
    for r in rows[head + 1:]:
        isin = str(r[col["isin"]] or "").strip()
        if not ISIN.match(isin):
            continue  # footnotes, empty rows
        maturity = r[col["maturity"]]
        out.append({"isin": isin, "coupon": r[col["coupon"]], "name": " ".join(str(r[col["name"]] or "").split()),
                    "maturity": maturity.date() if isinstance(maturity, datetime) else maturity,
                    "price": r[col["price"]], "yield": r[col["yield"]]})
    return day, out


def parse_types(workbook):
    """{ISIN: security type} from the Finanzagentur list (the type is only written in a group's first row)."""
    sheet = workbook[workbook.sheetnames[0]]
    kinds, kind, col = {}, None, None
    for r in sheet.iter_rows(max_col=20, max_row=2000, values_only=True):
        cells = [str(c or "").strip() for c in r]
        if col is None:
            if "WERTPAPIERART" in cells and "ISIN" in cells:
                col = {"kind": cells.index("WERTPAPIERART"), "isin": cells.index("ISIN")}
            continue
        if cells[col["kind"]]:
            kind = cells[col["kind"]]
        if ISIN.match(cells[col["isin"]]) and kind:
            kinds[cells[col["isin"]]] = kind
    if col is None:
        raise RefreshError("No header row with WERTPAPIERART and ISIN in the Finanzagentur list.")
    return kinds


def bund_rows(day, prices, kinds):
    """Rows in the bunds.csv schema. Inflation-linked securities (I/L) are left out, as in every snapshot."""
    rows = []
    for p in prices:
        kind = kinds.get(p["isin"], "")
        if "I/L" in p["name"] or "inflationsindex" in kind.lower():
            continue
        if p["price"] is None or p["yield"] is None or p["coupon"] is None or not isinstance(p["maturity"], date):
            raise RefreshError(f"Incomplete row for {p['isin']} in the price file.")
        row = dict.fromkeys(BUND_COLUMNS, "")
        row.update(BUND_CONSTANTS)
        row.update({
            "product_id": f"bund-{p['isin']}", "isin": p["isin"],
            "product_name": f"{p['name']} ({kind})" if kind else p["name"],
            "yield_pa": number(round(float(p["yield"]), 4)), "coupon_pa": number(p["coupon"]),
            "price": number(p["price"]), "maturity_date": p["maturity"].isoformat(),
            "interest_frequency": "annual" if float(p["coupon"]) else "none (zero coupon)",
            "as_of": day.isoformat(),
        })
        rows.append(row)
    return rows


def fetch_bunds():
    listing = net.fetch(BBK_LISTING)
    url = latest_price_file(listing)
    day, prices = parse_prices(read_xlsx(net.fetch_bytes(url, XLSX_MAX_BYTES)))
    kinds = parse_types(read_xlsx(net.fetch_bytes(FA_LIST, XLSX_MAX_BYTES)))
    return {"as_of": day, "rows": bund_rows(day, prices, kinds), "file": url}


# --- yield curve and €STR ------------------------------------------------------------------------

def sdmx_daily(text):
    """{date: value} from a Bundesbank SDMX CSV (lines 'YYYY-MM-DD,value,…'; '.' = no value)."""
    out = {}
    for line in text.splitlines():
        parts = line.split(",")
        if len(parts) >= 2 and re.fullmatch(r"\d{4}-\d{2}-\d{2}", parts[0]) and parts[1] not in ("", "."):
            out[date.fromisoformat(parts[0])] = parts[1]
    return out


def fetch_curve():
    """Par yields 1–10 years, all from the same (latest common) day."""
    series = {}
    for years in range(1, 11):
        key = CURVE_KEY.format(years)
        series[years] = (key, sdmx_daily(net.fetch(f"{SDMX}{key}?format=csv&lang=en&lastNObservations=5")))
    common = set.intersection(*(set(values) for _, values in series.values()))
    if not common:
        raise RefreshError("The Bundesbank curve has no day with all 10 maturities.")
    day = max(common)
    points = [{"maturity_years": str(y), "par_yield_pct": values[day], "date": day.isoformat(), "series": "BBSIS." + key}
              for y, (key, values) in series.items()]
    return {"date": day, "points": points}


def fetch_estr():
    text = net.fetch(f"{ESTR}?format=csvdata&detail=dataonly&lastNObservations=1")
    rows = [r for r in csv.DictReader(io.StringIO(text)) if r.get("OBS_VALUE")]
    if not rows:
        raise RefreshError("The ECB returned no €STR value.")
    return {"date": date.fromisoformat(rows[-1]["TIME_PERIOD"]), "value": rows[-1]["OBS_VALUE"]}


# --- checks and writing --------------------------------------------------------------------------

def validate(bunds, curve, estr, previous_isins, today):
    problems = []
    rows = bunds["rows"]
    if len(rows) < MIN_BUNDS:
        problems.append(f"only {len(rows)} Bunds (at least {MIN_BUNDS} expected)")
    for r in rows:
        y, price = float(r["yield_pa"]), float(r["price"])
        if not loader.isin_ok(r["isin"]):
            problems.append(f"invalid ISIN {r['isin']}")
        if not float(loader.YIELD_RANGE[0]) <= y <= float(loader.YIELD_RANGE[1]):
            problems.append(f"{r['isin']}: yield {y} % out of range")
        if not PRICE_RANGE[0] <= price <= PRICE_RANGE[1]:
            problems.append(f"{r['isin']}: price {price} out of range")
    for p in curve["points"]:
        if not float(loader.YIELD_RANGE[0]) <= float(p["par_yield_pct"]) <= float(loader.YIELD_RANGE[1]):
            problems.append(f"curve {p['maturity_years']} years: {p['par_yield_pct']} % out of range")
    if not -1 <= float(estr["value"]) <= 10:
        problems.append(f"€STR {estr['value']} % out of range")
    for label, d in (("Bund prices", bunds["as_of"]), ("yield curve", curve["date"]), ("€STR", estr["date"])):
        if d > today or (today - d).days > MAX_AGE_DAYS:
            problems.append(f"{label} dated {d:%d.%m.%Y} (must be within {MAX_AGE_DAYS} days before today)")
    if previous_isins:
        kept = len(previous_isins & {r["isin"] for r in rows}) / len(previous_isins)
        if kept < MIN_OVERLAP:
            problems.append(f"only {kept:.0%} of the previous snapshot's Bunds are in the new data")
    if problems:
        shown = "; ".join(problems[:5]) + (f" (+{len(problems) - 5} more)" if len(problems) > 5 else "")
        raise RefreshError(f"Checks failed, nothing was written: {shown}")


def write_csv(path, columns, rows):
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def sources_section(info):
    return (
        f"\n## Refresh {info['folder']} (automatic, `manage.py refresh_bunds`)\n"
        f"Retrieved {info['refreshed_at']}. Copied unchanged from `{info['copied_from']}/`: every file except the "
        f"three below (deposits and call money keep their own `as_of`).\n\n"
        "| File | Source | Data as of |\n|---|---|---|\n"
        f"| `bunds.csv` ({info['bunds']['count']} securities) | Deutsche Bundesbank reference prices "
        f"([{info['bunds']['file'].rsplit('/', 1)[-1]}]({info['bunds']['file']})) + Finanzagentur list of outstanding "
        f"securities (security type) | {info['bunds']['as_of']} |\n"
        f"| `yield_curve_bundesbank.csv` (1–10 years) | Bundesbank SDMX API, BBSIS …ZAR.ZI… | {info['curve']['date']} |\n"
        f"| `estr_ecb.csv` | ECB Data Portal, EST.B.EU000A2X2A25.WT | {info['estr']['date']} |\n"
    )


def write_snapshot(base, previous, today, bunds, curve, estr):
    """Write 03_input/products/<today>/ via a temporary folder; returns (folder, info)."""
    target = base / today.isoformat()
    tmp = base / f".refresh-{today.isoformat()}-tmp"
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir()
    info = {
        "folder": target.name, "copied_from": previous.name,
        "refreshed_at": timezone.localtime().strftime("%Y-%m-%d %H:%M"),
        "bunds": {"as_of": bunds["as_of"].isoformat(), "count": len(bunds["rows"]), "file": bunds["file"]},
        "curve": {"date": curve["date"].isoformat(), "points": len(curve["points"])},
        "estr": {"date": estr["date"].isoformat(), "value": estr["value"]},
    }
    try:
        for f in previous.iterdir():
            if f.is_file() and f.name not in REFRESHED + ("refresh.json", "SOURCES.md"):
                shutil.copy2(f, tmp / f.name)
        write_csv(tmp / "bunds.csv", BUND_COLUMNS, bunds["rows"])
        write_csv(tmp / "yield_curve_bundesbank.csv", ["maturity_years", "par_yield_pct", "date", "series"],
                  curve["points"])
        write_csv(tmp / "estr_ecb.csv", ["date", "estr_pct"],
                  [{"date": estr["date"].isoformat(), "estr_pct": estr["value"]}])
        sources = (previous / "SOURCES.md").read_text(encoding="utf-8") if (previous / "SOURCES.md").exists() else ""
        sources = sources.split(f"\n## Refresh {target.name} ")[0].rstrip("\n") + "\n"  # a re-run replaces today's note
        (tmp / "SOURCES.md").write_text(sources + sources_section(info), encoding="utf-8")
        (tmp / "refresh.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
        if target.exists():  # second run today: the new folder replaces this morning's
            old = base / f".refresh-{today.isoformat()}-old"
            if old.exists():
                shutil.rmtree(old)
            target.rename(old)
            tmp.rename(target)
            shutil.rmtree(old)
        else:
            tmp.rename(target)
    finally:
        if tmp.exists():
            shutil.rmtree(tmp)
    return target, info


def last_refresh(base=None):
    """refresh.json of the newest folder (None if it wasn't written by a refresh)."""
    try:
        path = loader.latest_dir(base) / "refresh.json"
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
    except (loader.SnapshotError, OSError, ValueError):
        return None


def run(base=None, today=None, load=True):
    """Fetch, check, write and (unless load=False) activate. Returns info incl. the loaded snapshot."""
    base = Path(base or loader.PRODUCTS_DIR)
    today = today or timezone.localdate()  # the real date: the folder name must sort after the existing ones
    previous = loader.latest_dir(base)
    if previous.name > today.isoformat():
        raise RefreshError(f"The newest folder ({previous.name}) is dated after today; nothing was written.")
    try:
        bunds, curve, estr = fetch_bunds(), fetch_curve(), fetch_estr()
    except net.FetchError as exc:
        raise RefreshError(f"{exc}. Nothing was written.") from exc
    previous_isins = {r["isin"] for r in loader.read_csv(previous / "bunds.csv")} if (previous / "bunds.csv").exists() \
        else set()
    validate(bunds, curve, estr, previous_isins, today)
    folder, info = write_snapshot(base, previous, today, bunds, curve, estr)
    info["snapshot"], info["created"] = loader.load(base) if load else (None, False)
    return info
