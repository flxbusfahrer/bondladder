"""Read bank exports (CSV or XLSX) into transactions. Pure Python, no Django.

Hardening: size and row caps, explicit encodings and delimiters, zip-bomb check
before openpyxl opens a file, formula cells without stored values rejected.
"""
import csv
import io
import re
import zipfile
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation

MAX_BYTES = 2 * 1024 * 1024
MAX_ROWS = 3000
MAX_COLS = 50
HEADER_SEARCH_ROWS = 30
XLSX_MAX_UNCOMPRESSED = 50 * 1024 * 1024
XLSX_MAX_RATIO = 100


class StatementError(ValueError):
    """A problem the user can fix (shown as a message, never a stack trace)."""


@dataclass
class Table:
    header: list[str]
    rows: list[list]


@dataclass(frozen=True)
class ParsedTransaction:
    date: date
    amount: Decimal
    description: str  # masked; this is what gets stored
    match_text: str  # description + booking type + counterparty, for categorising only (never stored)


# ---------- reading ----------

def read_table(filename: str, data: bytes) -> Table:
    if len(data) > MAX_BYTES:
        raise StatementError("The file is larger than 2 MB. Please export a shorter period.")
    if data[:4] == b"\xd0\xcf\x11\xe0":
        raise StatementError("This is an old Excel file (.xls). Please save it as CSV or XLSX and upload it again.")
    if data[:4] == b"PK\x03\x04":
        return _read_xlsx(data)
    if filename.lower().endswith((".xlsx", ".xls")):
        raise StatementError("This file doesn't look like a valid Excel file.")
    return _read_csv(data)


def _decode(data: bytes) -> str:
    for encoding in ("utf-8-sig", "cp1252"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("latin-1")  # never fails


def _read_csv(data: bytes) -> Table:
    text = _decode(data)
    candidates = []
    for delimiter in (";", "\t", ","):
        rows = []
        for i, row in enumerate(csv.reader(io.StringIO(text), delimiter=delimiter)):
            if i > MAX_ROWS + HEADER_SEARCH_ROWS:
                raise StatementError(f"The file has more than {MAX_ROWS} rows. Please export a shorter period.")
            rows.append([cell.strip() for cell in row[:MAX_COLS]])
        header_index = find_header(rows)
        if header_index is not None:
            return Table(rows[header_index], rows[header_index + 1:])
        candidates.append(rows)
    return _fallback_table(candidates)


def check_zip(data: bytes):
    """Reject files that aren't a ZIP container or unpack unusually large (zip bomb). Also used by products.refresh."""
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            infos = archive.infolist()
    except zipfile.BadZipFile:
        raise StatementError("This file doesn't look like a valid Excel file.")
    uncompressed = sum(i.file_size for i in infos)
    compressed = sum(i.compress_size for i in infos) or 1
    if uncompressed > XLSX_MAX_UNCOMPRESSED or uncompressed / compressed > XLSX_MAX_RATIO:
        raise StatementError("This Excel file is unusually large when unpacked and was rejected for safety.")


def _xlsx_rows(data: bytes, data_only: bool) -> list[list]:
    from openpyxl import load_workbook

    workbook = load_workbook(io.BytesIO(data), read_only=True, data_only=data_only)
    try:
        sheet = workbook.active
        rows = []
        for i, row in enumerate(sheet.iter_rows(max_col=MAX_COLS, values_only=True)):
            if i > MAX_ROWS + HEADER_SEARCH_ROWS:  # our own cap: the sheet's declared size can lie
                raise StatementError(f"The file has more than {MAX_ROWS} rows. Please export a shorter period.")
            rows.append(list(row))
        return rows
    finally:
        workbook.close()


def _read_xlsx(data: bytes) -> Table:
    check_zip(data)
    try:
        formulas = _xlsx_rows(data, data_only=False)
        values = _xlsx_rows(data, data_only=True)
    except StatementError:
        raise
    except Exception:
        raise StatementError("This Excel file couldn't be read. Please export it as CSV instead.")
    for r, row in enumerate(formulas):
        for c, cell in enumerate(row):
            if isinstance(cell, str) and cell.startswith("=") and values[r][c] is None:
                raise StatementError(
                    "The file contains formulas without stored results. Open it in Excel, save it, and upload it "
                    "again, or export it as CSV."
                )
    rows = [[_xlsx_cell(cell) for cell in row] for row in values]
    while rows and not any(cell not in (None, "") for cell in rows[-1]):
        rows.pop()
    header_index = find_header(rows)
    if header_index is not None:
        return Table([str(c or "").strip() for c in rows[header_index]], rows[header_index + 1:])
    return _fallback_table([rows])


def _xlsx_cell(cell):
    return cell.strip() if isinstance(cell, str) else cell


def _fallback_table(candidates: list[list[list]]) -> Table:
    """No known header: take the widest consistent row as header and let the user map columns."""
    best = max(candidates, key=lambda rows: max((len([c for c in r if c not in (None, "")]) for r in rows[:HEADER_SEARCH_ROWS]), default=0))
    widths = [len([c for c in r if c not in (None, "")]) for r in best[:HEADER_SEARCH_ROWS]]
    if not widths or max(widths) < 3:
        raise StatementError("No table with at least three columns was found in the file.")
    index = widths.index(max(widths))
    return Table([str(c or "").strip() for c in best[index]], best[index + 1:])


# ---------- column detection ----------

DATE_KEYS = ("buchungstag", "buchungsdatum", "datum", "date")
DATE_EXACT = ("buchung",)
AMOUNT_KEYS = ("betrag", "umsatz", "amount")
DEBIT_KEYS = ("soll", "debit", "ausgang")
CREDIT_KEYS = ("haben", "credit", "eingang")
DESCRIPTION_KEYS = ("verwendungszweck", "beschreibung", "description", "reference", "purpose")
KIND_KEYS = ("buchungstext", "umsatztyp", "vorgang", "transaction type")
COUNTERPARTY_KEYS = ("beguenstigter", "begünstigter", "zahlungspflichtig", "zahlungsempf", "auftraggeber", "empfänger", "payee", "counterparty", "name")
STATUS_KEYS = ("status",)
NOT_A_DATE = ("wertstellung", "valuta")
NOT_AN_AMOUNT = ("saldo", "balance", "kontostand", "währung", "waehrung", "currency")


def _find_all(header_lower, keys):
    return [i for i, h in enumerate(header_lower) if any(key in h for key in keys)]


def _find(header_lower, keys, exact=(), exclude=()):
    for key in keys:
        for i, h in enumerate(header_lower):
            if key in h and not any(x in h for x in exclude):
                return i
    for i, h in enumerate(header_lower):
        if h in exact:
            return i
    return None


def detect_mapping(header: list[str]) -> dict | None:
    """Map known header names to column indices. None if date/amount/description can't be found."""
    lower = [str(h or "").strip().lower() for h in header]
    mapping = {
        "date": _find(lower, DATE_KEYS, DATE_EXACT, NOT_A_DATE),
        "amount": _find(lower, AMOUNT_KEYS, exclude=NOT_AN_AMOUNT),
        "debit": _find(lower, DEBIT_KEYS),
        "credit": _find(lower, CREDIT_KEYS),
        "description": _find(lower, DESCRIPTION_KEYS),
        "kind": _find(lower, KIND_KEYS),
        "counterparty": _find_all(lower, COUNTERPARTY_KEYS),  # some banks have payer and payee columns
        "status": _find(lower, STATUS_KEYS),
    }
    has_amount = mapping["amount"] is not None or (mapping["debit"] is not None and mapping["credit"] is not None)
    if mapping["date"] is None or not has_amount or mapping["description"] is None:
        return None
    if mapping["amount"] is not None:
        mapping["debit"] = mapping["credit"] = None
    return mapping


def find_header(rows: list[list]) -> int | None:
    for i, row in enumerate(rows[:HEADER_SEARCH_ROWS]):
        if len(row) >= 3 and detect_mapping([str(c or "") for c in row]):
            return i
    return None


# ---------- values ----------

DATE_FORMATS = ("%d.%m.%Y", "%d.%m.%y", "%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y")
EXCEL_EPOCH = date(1899, 12, 30)


def parse_date(value) -> date | None:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return EXCEL_EPOCH + timedelta(days=int(value)) if 20000 < value < 80000 else None
    text = str(value or "").strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def parse_amount(value) -> Decimal | None:
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float, Decimal)):
        return Decimal(str(value)).quantize(Decimal("0.01"))
    text = str(value).strip().replace("−", "-").replace("€", "").replace("EUR", "")
    text = text.replace("\xa0", "").replace(" ", "").replace("'", "")
    if not text:
        return None
    negative = text.startswith("-") or text.endswith("-")
    text = text.strip("+-")
    if "," in text and "." in text:
        decimal_sep = "," if text.rfind(",") > text.rfind(".") else "."
    elif "," in text:
        decimal_sep = ","
    elif "." in text and len(text.rsplit(".", 1)[1]) == 2:
        decimal_sep = "."
    else:
        decimal_sep = None
    thousands = {",": ".", ".": ",", None: ".,"}[decimal_sep]
    for sep in thousands:
        text = text.replace(sep, "")
    if decimal_sep:
        text = text.replace(decimal_sep, ".")
    try:
        amount = Decimal(text).quantize(Decimal("0.01"))
    except InvalidOperation:
        return None
    return -amount if negative else amount


IBAN = re.compile(r"\b[A-Z]{2}\d{2}(?:\s?[A-Z0-9]){11,30}\b")
LONG_NUMBER = re.compile(r"\d[\d\s-]{7,}\d")
EMAIL = re.compile(r"\S+@\S+\.\w+")


def mask(text: str) -> str:
    """Remove account numbers, long references and e-mail addresses before storing."""
    text = IBAN.sub("[IBAN]", text)
    text = EMAIL.sub("[E-MAIL]", text)
    text = LONG_NUMBER.sub("[NUMBER]", text)
    return re.sub(r"\s+", " ", text).strip()[:140]


def _cell(row, index):
    if index is None or index >= len(row):
        return None
    return row[index]


def parse_rows(table: Table, mapping: dict) -> tuple[list[ParsedTransaction], int]:
    """Returns (transactions, number of skipped rows). Pending ("vorgemerkt") rows are skipped."""
    transactions, skipped = [], 0
    for row in table.rows:
        if len(transactions) >= MAX_ROWS:
            raise StatementError(f"The file has more than {MAX_ROWS} transactions. Please export a shorter period.")
        if not any(c not in (None, "") for c in row):
            continue
        status = str(_cell(row, mapping.get("status")) or "").lower()
        if "vorgemerkt" in status or "pending" in status or (
            mapping.get("status") is None and any("vorgemerkt" in str(c).lower() for c in row if c)
        ):
            skipped += 1
            continue
        when = parse_date(_cell(row, mapping["date"]))
        if mapping.get("amount") is not None:
            amount = parse_amount(_cell(row, mapping["amount"]))
        else:
            debit = parse_amount(_cell(row, mapping["debit"])) or Decimal("0")
            credit = parse_amount(_cell(row, mapping["credit"])) or Decimal("0")
            amount = abs(credit) - abs(debit) if (debit or credit) else None
        if when is None or amount is None:
            skipped += 1  # footer lines such as "Kontostand", or malformed rows
            continue
        description = str(_cell(row, mapping["description"]) or "")
        kind = str(_cell(row, mapping.get("kind")) or "")
        counterparty = " ".join(str(_cell(row, i) or "") for i in mapping.get("counterparty") or [])
        stored = mask(f"{kind} · {description}" if kind and kind.lower() not in description.lower() else description)
        transactions.append(ParsedTransaction(when, amount, stored, f"{kind} {description} {counterparty}".lower()))
    return transactions, skipped
