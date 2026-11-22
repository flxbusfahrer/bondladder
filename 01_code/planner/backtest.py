"""Backtest of the kill criterion (phase 4e): does locking a rate beat floating call money?

For every start month and horizon (12 / 24 months):
- fixed legs, locked at the start: the German MFI new-business rate for household time deposits
  (≤ 1 year, 1–2 years) and the Bund zero-coupon yield (1 / 2 years);
- floating legs, realised month by month: the MFI overnight rate for households (a passive saver,
  current accounts included) and €STR (a call-money account that passes on ECB rates in full).

Assumptions (also shown in the app): MFI rates are averages over all German banks, so both legs
are below the best offers on comparison sites; €STR is a proxy, not an account rate; promo-rate
rotation can't be backtested because no history of promotional rates exists. Gross spreads; above
the saver's allowance multiply by 0.736 (26.375 % tax).
"""
import csv
import json
import statistics
from datetime import date
from pathlib import Path

from django.conf import settings

from core.texts import T

BACKTEST_DIR = Path(settings.BASE_DIR).parent / "03_input" / "backtest"
RATES_CSV = BACKTEST_DIR / "rates_monthly.csv"
RESULTS_CSV = BACKTEST_DIR / "results.csv"
SUMMARY_JSON = BACKTEST_DIR / "summary.json"
KILL_PP = 0.30
TAX_FACTOR = 1 - 0.26375
HORIZONS = {12: ("td_1y", "bund_1y"), 24: ("td_1_2y", "bund_2y")}
REGIMES = [  # by start month
    ("Zero rates (start 2020–2021)", "2020-01", "2021-12"),
    ("Rate hikes (start Jan 2022 – Sep 2023)", "2022-01", "2023-09"),
    ("Peak and cuts (start Oct 2023 onwards)", "2023-10", "2099-12"),
]
# summary.json stores the English labels; they are translated when the page shows them (load_summary).
REGIME_TEXT = {
    "Zero rates (start 2020–2021)": T("Zero rates (start 2020–2021)"),
    "Rate hikes (start Jan 2022 – Sep 2023)": T("Rate hikes (start Jan 2022 – Sep 2023)"),
    "Peak and cuts (start Oct 2023 onwards)": T("Peak and cuts (start Oct 2023 onwards)"),
}
COLUMNS = ["month", "overnight", "td_1y", "td_1_2y", "bund_1y", "bund_2y", "estr"]


def read_rates(path=RATES_CSV):
    rows = []
    with Path(path).open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            rows.append({k: (row[k] if k == "month" else (float(row[k]) if row[k] else None)) for k in COLUMNS})
    return rows


def realised(path_pct):
    """Annualised return of a floating rate, compounded monthly (rates in percent p.a.)."""
    growth = 1.0
    for r in path_pct:
        growth *= 1 + r / 1200
    return (growth ** (12 / len(path_pct)) - 1) * 100


def run(rates):
    results = []
    for horizon, (td_key, bund_key) in HORIZONS.items():
        for i, start in enumerate(rates):
            window = rates[i:i + horizon]
            if len(window) < horizon or any(m["overnight"] is None or m["estr"] is None for m in window):
                continue
            if start[td_key] is None:
                continue
            overnight = realised([m["overnight"] for m in window])
            estr = realised([m["estr"] for m in window])
            td, bund = start[td_key], start[bund_key]
            results.append({
                "start": start["month"], "horizon": horizon, "deposit": td, "bund": bund,
                "overnight": round(overnight, 4), "estr": round(estr, 4),
                "deposit_vs_overnight": round(td - overnight, 4), "deposit_vs_estr": round(td - estr, 4),
                "bund_vs_estr": round(bund - estr, 4) if bund is not None else None,
            })
    return results


def stats(values):
    if not values:
        return None
    return {
        "n": len(values), "mean": round(statistics.mean(values), 2), "min": round(min(values), 2),
        "max": round(max(values), 2),
        "share_above_kill_gross": round(sum(v > KILL_PP for v in values) / len(values) * 100),
        "share_above_kill_taxed": round(sum(v * TAX_FACTOR > KILL_PP for v in values) / len(values) * 100),
    }


def summarise(results, rates):
    out = {"period": f"{rates[0]['month']} – {rates[-1]['month']}", "kill_pp": KILL_PP, "horizons": {}}
    for horizon in HORIZONS:
        rows = [r for r in results if r["horizon"] == horizon]
        if not rows:
            continue
        block = {"starts": f"{rows[0]['start']} – {rows[-1]['start']}", "all": {}, "regimes": []}
        for key in ("deposit_vs_overnight", "deposit_vs_estr", "bund_vs_estr"):
            block["all"][key] = stats([r[key] for r in rows if r[key] is not None])
        for label, lo, hi in REGIMES:
            sub = [r for r in rows if lo <= r["start"] <= hi]
            if sub:
                block["regimes"].append({
                    "label": label, "n": len(sub),
                    "deposit_vs_estr": stats([r["deposit_vs_estr"] for r in sub]),
                    "deposit_vs_overnight": stats([r["deposit_vs_overnight"] for r in sub]),
                })
        out["horizons"][str(horizon)] = block
    return out


def write(results, summary):
    BACKTEST_DIR.mkdir(parents=True, exist_ok=True)
    with RESULTS_CSV.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(results[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    summary["generated"] = date.today().isoformat()
    SUMMARY_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")


def load_summary():
    try:
        summary = json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    for block in summary.get("horizons", {}).values():
        for regime in block.get("regimes", []):
            regime["label"] = REGIME_TEXT.get(regime["label"], regime["label"])
    return summary
