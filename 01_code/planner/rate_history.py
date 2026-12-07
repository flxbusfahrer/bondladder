"""Historical call-money yardstick for the break-even ("How we rank", section 6).

A fixed-rate rung's break-even is the average call-money rate (effective, % p.a.) that would end with the same amount
(`Rung.break_even`). The past can't say what call money will pay, but it shows how high floating rates have ever
averaged: for each horizon, the best rolling window of €STR (call money that passes on ECB rates in full) and of the
average German household overnight rate (a passive saver). Rates are compounded monthly and annualised, the same
basis as the break-even. Source: the official monthly series in 03_input/backtest/rates_monthly.csv.
"""
from datetime import date

from planner import backtest

HORIZONS = (12, 24, 36)  # months
SERIES = ("estr", "overnight")


def _month(text):
    year, month = text.split("-")
    return date(int(year), int(month), 1)


def best_windows(path=backtest.RATES_CSV, horizons=HORIZONS):
    """{"start", "end", "series": {name: [{"months", "rate", "from"} per horizon]}}, or None without data.

    "rate" is the highest annualised average over any full window of that length, "from" its first month.
    """
    try:
        rows = backtest.read_rates(path)
    except (OSError, ValueError, KeyError):
        return None
    if not rows:
        return None
    series = {}
    for name in SERIES:
        points = [(r["month"], r[name]) for r in rows if r[name] is not None]
        cells = []
        for months in horizons:
            best = None
            for i in range(len(points) - months + 1):
                rate = backtest.realised([v for _, v in points[i:i + months]])
                if best is None or rate > best[0]:
                    best = (rate, points[i][0])
            cells.append({"months": months, "rate": None if best is None else round(best[0], 2),
                          "from": None if best is None else _month(best[1])})
        series[name] = cells
    return {"start": _month(rows[0]["month"]), "end": _month(rows[-1]["month"]), "series": series}
