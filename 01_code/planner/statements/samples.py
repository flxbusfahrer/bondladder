"""Synthetic bank exports for tests and the demo. All names and numbers are fictional.

The formats imitate typical German bank CSV layouts (approximations, not exact
copies of any bank's format): semicolons, decimal commas, cp1252 or UTF-8,
preamble lines, debit/credit columns and pending rows.
"""
import csv
import io
import random
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal


@dataclass(frozen=True)
class SampleTx:
    date: date
    amount: Decimal
    counterparty: str
    kind: str
    purpose: str
    pending: bool = False


def _d(x) -> Decimal:
    return Decimal(str(x)).quantize(Decimal("0.01"))


def _month_starts(end: date, months: int):
    first = date(end.year, end.month, 1)
    for _ in range(months):
        first = date(first.year - (first.month == 1), (first.month - 2) % 12 + 1, 1)
        yield first


def generate(end: date, months: int = 6, seed: int = 42) -> list[SampleTx]:
    """A student with a working-student salary on the 28th, rent, subscriptions, groceries, a savings plan…"""
    rng = random.Random(seed)
    txs: list[SampleTx] = []
    for start in sorted(_month_starts(end, months)):
        y, m = start.year, start.month

        def day(n):
            return date(y, m, n)

        txs += [
            SampleTx(day(1), _d(-450), "Studierendenwerk Musterstadt", "Dauerauftrag", "Miete Wohnheim Zimmer 214"),
            SampleTx(day(1), _d(300), "Erika Mustermann", "Gutschrift", "Unterhalt"),
            SampleTx(day(3), _d(-45), "Stadtwerke Musterstadt", "Lastschrift", f"Abschlag Strom {m:02d}/{y} Kd-Nr 12345678"),
            SampleTx(day(5), _d(-14.99), "Telefonica Germany", "Lastschrift", "Mobilfunk Rechnung"),
            SampleTx(day(8), _d(-13.99), "Netflix International B.V.", "Lastschrift", "Netflix Abo"),
            SampleTx(day(10), _d(-58), "DB Vertrieb GmbH", "Lastschrift", "Deutschlandticket"),
            SampleTx(day(15), _d(-100), "Musterbroker AG", "Dauerauftrag", "Sparplan ETF"),
            SampleTx(day(28), _d(1100), "Beispiel Software GmbH", "Gehalt/Rente", f"Gehalt {m:02d}/{y} Werkstudent"),
        ]
        if m in (1, 4, 7, 10):
            txs.append(SampleTx(day(15), _d(-55.08), "Rundfunk ARD ZDF DRadio", "Lastschrift", "Rundfunkbeitrag Beitragsnr 987654321"))
        for week in range(4):
            txs.append(SampleTx(day(2 + week * 7), -_d(rng.uniform(25, 60)), rng.choice(["REWE Markt", "ALDI SUED", "LIDL", "dm-drogerie markt"]), "Kartenzahlung", "Einkauf"))
            txs.append(SampleTx(day(4 + week * 7), -_d(rng.uniform(6, 25)), rng.choice(["Mensa Uni", "Lieferando", "Cafe Central"]), "Kartenzahlung", "Essen"))
        txs.append(SampleTx(day(12), -_d(rng.uniform(15, 80)), "AMAZON EU S.A R.L.", "Lastschrift", "Bestellung 302-1234567-7654321"))
        txs.append(SampleTx(day(20), _d(-50), "Sparkasse Musterstadt", "Bargeldauszahlung", "Geldautomat"))
        txs.append(SampleTx(day(22), _d(-200), "Max Mustermann", "Überweisung", "Umbuchung auf eigenes Konto"))
    # one-off: a holiday flight, and a pending card payment at the end
    txs.append(SampleTx(sorted(_month_starts(end, months))[2] + timedelta(days=17), _d(-389), "Eurowings GmbH", "Kartenzahlung", "Flug"))
    txs.append(SampleTx(end, _d(-23.40), "REWE Markt", "Kartenzahlung", "Einkauf", pending=True))
    return sorted(txs, key=lambda t: t.date)


def _de_amount(amount: Decimal) -> str:
    return f"{amount:.2f}".replace(".", ",")


def sparkasse_style(txs) -> bytes:
    out = io.StringIO()
    w = csv.writer(out, delimiter=";", quoting=csv.QUOTE_ALL, lineterminator="\r\n")
    w.writerow(["Auftragskonto", "Buchungstag", "Valutadatum", "Buchungstext", "Verwendungszweck",
                "Beguenstigter/Zahlungspflichtiger", "Kontonummer/IBAN", "BIC (SWIFT-Code)", "Betrag", "Waehrung", "Info"])
    for t in txs:
        if t.pending:
            continue
        w.writerow(["DE00123456780000000001", t.date.strftime("%d.%m.%y"), t.date.strftime("%d.%m.%y"), t.kind.upper(),
                    t.purpose, t.counterparty, "DE89370400440532013000", "TESTDEFFXXX", _de_amount(t.amount), "EUR", "Umsatz gebucht"])
    return out.getvalue().encode("cp1252")


def ing_style(txs) -> bytes:
    out = io.StringIO()
    out.write("Umsatzanzeige;Datei erstellt am: 01.01.2026 10:00\n\nIBAN;DE00 1234 5678 0000 0000 01\nKontoname;Girokonto\n"
              "Bank;Beispielbank\nKunde;Max Mustermann\nZeitraum;letzte 6 Monate\n\nSortierung;Datum absteigend\n\n")
    w = csv.writer(out, delimiter=";", lineterminator="\n")
    w.writerow(["Buchung", "Valuta", "Auftraggeber/Empfänger", "Buchungstext", "Verwendungszweck", "Saldo", "Währung", "Betrag", "Währung"])
    balance = Decimal("1500")
    for t in sorted((t for t in txs if not t.pending), key=lambda t: t.date, reverse=True):
        balance -= t.amount
        w.writerow([t.date.strftime("%d.%m.%Y"), t.date.strftime("%d.%m.%Y"), t.counterparty, t.kind, t.purpose,
                    f"{balance:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), "EUR",
                    f"{t.amount:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), "EUR"])
    return out.getvalue().encode("utf-8-sig")


def dkb_style(txs) -> bytes:
    out = io.StringIO()
    out.write('"Konto";"Girokonto DE00123456780000000001"\n""\n"Kontostand vom 01.01.2026:";"1.500,00 €"\n""\n')
    w = csv.writer(out, delimiter=";", quoting=csv.QUOTE_ALL, lineterminator="\n")
    w.writerow(["Buchungsdatum", "Wertstellung", "Status", "Zahlungspflichtige*r", "Zahlungsempfänger*in", "Verwendungszweck",
                "Umsatztyp", "IBAN", "Betrag (€)", "Gläubiger-ID", "Mandatsreferenz", "Kundenreferenz"])
    for t in sorted(txs, key=lambda t: t.date, reverse=True):
        payer, payee = ("Max Mustermann", t.counterparty) if t.amount < 0 else (t.counterparty, "Max Mustermann")
        w.writerow([t.date.strftime("%d.%m.%y"), t.date.strftime("%d.%m.%y"), "Vorgemerkt" if t.pending else "Gebucht",
                    payer, payee, t.purpose, "Ausgang" if t.amount < 0 else "Eingang", "DE89370400440532013000",
                    _de_amount(t.amount), "", "", ""])
    return out.getvalue().encode("utf-8")


def soll_haben_style(txs) -> bytes:
    out = io.StringIO()
    w = csv.writer(out, delimiter=";", lineterminator="\n")
    w.writerow(["Datum", "Empfänger/Auftraggeber", "Vorgang", "Verwendungszweck", "Soll", "Haben"])
    for t in txs:
        if t.pending:
            continue
        w.writerow([t.date.strftime("%d.%m.%Y"), t.counterparty, t.kind, t.purpose,
                    _de_amount(-t.amount) if t.amount < 0 else "", _de_amount(t.amount) if t.amount > 0 else ""])
    return out.getvalue().encode("cp1252")


def xlsx_style(txs) -> bytes:
    from openpyxl import Workbook

    wb = Workbook()
    ws = wb.active
    ws.append(["Kontoauszug Girokonto"])
    ws.append([])
    ws.append(["Buchungsdatum", "Empfänger", "Buchungstext", "Verwendungszweck", "Betrag"])
    for t in txs:
        if not t.pending:
            ws.append([t.date, t.counterparty, t.kind, t.purpose, float(t.amount)])
    buffer = io.BytesIO()
    wb.save(buffer)
    return buffer.getvalue()


WRITERS = {
    "sparkasse_style.csv": sparkasse_style,
    "ing_style.csv": ing_style,
    "dkb_style.csv": dkb_style,
    "soll_haben_style.csv": soll_haben_style,
    "excel_style.xlsx": xlsx_style,
}
