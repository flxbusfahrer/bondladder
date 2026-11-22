"""Offline stand-ins for the refresh downloads (products.refresh): the same formats as the real files
(Bundesbank listing page and monthly XLSX, Finanzagentur XLSX, Bundesbank SDMX CSV, ECB CSV), built from the
committed bunds.csv so the ISINs match the demo snapshot."""
import csv
import io
from datetime import datetime
from unittest import mock

from openpyxl import Workbook

from products import fetch as net
from products import loader, refresh

TRADING_DAY = "20.11.2026"
PRICE_FILE = ("/resource/blob/972722/ef0b4f60508293f7aca70fa2216b1b45/472B63F073F071307366337C94F8C870/"
              "2026-11-excel-data.xlsx")
LISTING = f"""<html><body>
<a href="/resource/blob/972700/414785491dbb07dc7d400364de768448/472B63F073F071307366337C94F8C870/2026-10-excel-data.xlsx">Okt</a>
<a href="{PRICE_FILE}">Nov</a>
<a href="https://evil.example/2027-01-excel-data.xlsx">not ours</a>
</body></html>"""
HEADER = ["ISIN", "Kupon", "Bezeichnung\n1)", "Fälligkeit", "Rest-\nlaufzeit\nJ/M", "Emissions-\nvolumen\n(Mrd. EUR)",
          "Kurs 2)", "Rendite\nin %", "Kurs plus\nStückzinsen"]


def committed_bunds():
    return loader.read_csv(loader.latest_dir() / "bunds.csv")


def xlsx(workbook):
    buffer = io.BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()


def price_xlsx(rows, shift=0.1, limit=None):
    """Two trading days; the newer one (TRADING_DAY) has every yield moved by `shift` pp."""
    wb = Workbook()
    wb.remove(wb.active)
    for day, delta in (("19.11.2026", 0.0), (TRADING_DAY, shift)):
        ws = wb.create_sheet(day)
        ws.append([f"Kurse/Renditen börsennotierter Bundeswertpapiere vom {day}"])
        ws.append(HEADER)
        for r in rows[:limit]:
            name = r["product_name"].split(" (")[0]
            ws.append([r["isin"], float(r["coupon_pa"]), name, datetime.fromisoformat(r["maturity_date"]), "1/0", 20,
                       float(r["price"]), float(r["yield_pa"]) + delta, float(r["price"]) + 1])
        ws.append(["DE0001030559", 0.5, "DBRI 0.5 04/15/30 I/L", datetime(2030, 4, 15), "3/5", 10, 99.0, 1.1, 99.5])
        ws.append(["1) BKO = Bundesschatzanweisung, OBL = Bundesobligation, DBR = Bundesanleihe"])
    return xlsx(wb)


def types_xlsx(rows):
    wb = Workbook()
    ws = wb.active
    ws.title = "Wertpapierliste"
    for _ in range(3):
        ws.append([None])
    ws.append(["WERTPAPIERART", "ISIN ", "KUPON", "LAUFZEIT AB", "FÄLLIGKEIT", "31.10.2026"])
    ws.append(["10-jährige inflationsindexierte Anleihen des Bundes", "DE0001030559", "0,500", "", "15.04.2030", 1])
    kind = None
    for r in rows:
        new = r["product_name"].split(" (", 1)[1][:-1] if " (" in r["product_name"] else "Bundesobligationen"
        ws.append([new if new != kind else None, r["isin"], r["coupon_pa"], "", "", 1])
        kind = new
    return xlsx(wb)


def sdmx(years, value):
    return ("﻿\"\",BBSIS.D.I.ZAR.ZI…,FLAGS\n\"\",\"Yields … / daily data\",\nDecimals,2,\n"
            f"2026-11-19,{value - 0.01:.2f},\n2026-11-20,{value:.2f},\n")


ESTR_CSV = "KEY,FREQ,BENCHMARK_ITEM,DATA_TYPE_EST,TIME_PERIOD,OBS_VALUE\nEST.B.EU000A2X2A25.WT,B,EU000A2X2A25,WT,2026-11-20,2.441\n"


def responses(rows=None, shift=0.1, limit=None):
    rows = rows if rows is not None else committed_bunds()
    out = {refresh.BBK_LISTING: LISTING.encode(), "https://www.bundesbank.de" + PRICE_FILE: price_xlsx(rows, shift, limit),
           refresh.FA_LIST: types_xlsx(rows),
           f"{refresh.ESTR}?format=csvdata&detail=dataonly&lastNObservations=1": ESTR_CSV.encode()}
    for years in range(1, 11):
        out[f"{refresh.SDMX}{refresh.CURVE_KEY.format(years)}?format=csv&lang=en&lastNObservations=5"] = \
            sdmx(years, 2.9 + 0.08 * years).encode()
    return out


def offline(**kwargs):
    """Patch the downloads: known URLs return the stand-ins, anything else fails like a network error."""
    table = responses(**kwargs)

    def fetch_bytes(url, max_bytes=net.MAX_BYTES):
        net.check_url(url)
        if url not in table:
            raise net.FetchError(f"unexpected URL in test: {url}")
        return table[url]

    return mock.patch.multiple(net, fetch_bytes=fetch_bytes, fetch=lambda url, max_bytes=net.MAX_BYTES:
                               fetch_bytes(url, max_bytes).decode("utf-8-sig"))


def isins(path):
    with path.open(encoding="utf-8") as fh:
        return {r["isin"] for r in csv.DictReader(fh)}
