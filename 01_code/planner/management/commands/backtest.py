"""`manage.py backtest [--fetch]`: rebuild the kill-criterion backtest (phase 4e).

--fetch downloads the official monthly series (ECB MIR and €STR, Bundesbank yields) into
03_input/backtest/rates_monthly.csv; without it the committed file is used (works offline).
"""
import csv
import io
import urllib.request
from collections import defaultdict
from urllib.parse import urlparse

from django.core.management.base import BaseCommand, CommandError

from planner import backtest

START = "2019-10"  # €STR starts in October 2019
ALLOWED_HOSTS = {"data-api.ecb.europa.eu", "api.statistiken.bundesbank.de"}
MAX_BYTES = 5_000_000
ECB = "https://data-api.ecb.europa.eu/service/data/"
BBK = "https://api.statistiken.bundesbank.de/rest/data/BBSIS/"
SERIES = {
    "overnight": ECB + "MIR/M.DE.B.L21.A.R.A.2250.EUR.N",  # households, overnight deposits, new business
    "td_1y": ECB + "MIR/M.DE.B.L22.F.R.A.2250.EUR.N",  # households, agreed maturity ≤ 1 year
    "td_1_2y": ECB + "MIR/M.DE.B.L22.G.R.A.2250.EUR.N",  # households, agreed maturity 1–2 years
    "estr": ECB + "EST/B.EU000A2X2A25.WT",  # €STR, daily → monthly average
    "bund_1y": BBK + "M.I.ZAR.ZI.EUR.S1311.B.A604.R01XX.R.A.A._Z._Z.A",
    "bund_2y": BBK + "M.I.ZAR.ZI.EUR.S1311.B.A604.R02XX.R.A.A._Z._Z.A",
}


def fetch(url):
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
        raise CommandError(f"Refusing to fetch {url}")
    with urllib.request.urlopen(url, timeout=30) as response:  # noqa: S310 (allowlisted https host)
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise CommandError(f"Response too large: {url}")
    return data.decode("utf-8-sig")


def ecb_monthly(url):
    text = fetch(f"{url}?format=csvdata&detail=dataonly&startPeriod={START}")
    sums = defaultdict(list)
    for row in csv.DictReader(io.StringIO(text)):
        if row.get("OBS_VALUE"):
            sums[row["TIME_PERIOD"][:7]].append(float(row["OBS_VALUE"]))
    return {m: round(sum(v) / len(v), 4) for m, v in sums.items()}


def bbk_monthly(url):
    text = fetch(f"{url}?format=csv&lang=en&startPeriod={START}")
    out = {}
    for line in text.splitlines():
        parts = line.split(",")
        if len(parts) >= 2 and len(parts[0]) == 7 and parts[0][4] == "-" and parts[1] not in ("", "."):
            out[parts[0]] = float(parts[1])
    return out


class Command(BaseCommand):
    help = "Run the kill-criterion backtest (official MFI, €STR and Bund data)."

    def add_arguments(self, parser):
        parser.add_argument("--fetch", action="store_true", help="Download fresh data first (internet).")

    def handle(self, *args, fetch=False, **options):
        if fetch:
            series = {k: (bbk_monthly(u) if u.startswith(BBK) else ecb_monthly(u)) for k, u in SERIES.items()}
            months = sorted(set().union(*series.values()))
            months = [m for m in months if m >= START and series["overnight"].get(m) is not None]
            backtest.BACKTEST_DIR.mkdir(parents=True, exist_ok=True)
            with backtest.RATES_CSV.open("w", newline="", encoding="utf-8") as fh:
                writer = csv.writer(fh, lineterminator="\n")
                writer.writerow(backtest.COLUMNS)
                for m in months:
                    writer.writerow([m] + [series[k].get(m, "") for k in backtest.COLUMNS[1:]])
            self.stdout.write(f"Fetched {len(months)} months ({months[0]} – {months[-1]}).")
        if not backtest.RATES_CSV.exists():
            raise CommandError(f"{backtest.RATES_CSV} missing; run with --fetch once.")
        rates = backtest.read_rates()
        results = backtest.run(rates)
        summary = backtest.summarise(results, rates)
        backtest.write(results, summary)
        self.stdout.write(self.style.SUCCESS(f"{len(results)} start months evaluated → {backtest.SUMMARY_JSON.name}"))
