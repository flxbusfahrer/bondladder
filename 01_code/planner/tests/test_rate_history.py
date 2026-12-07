import csv
import tempfile
from datetime import date
from pathlib import Path
from unittest import TestCase

from planner import backtest, rate_history


def write_rates(folder, estr, overnight):
    path = Path(folder) / "rates.csv"
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(backtest.COLUMNS)
        for i, (e, o) in enumerate(zip(estr, overnight)):
            w.writerow([f"{2020 + i // 12}-{i % 12 + 1:02d}", o, "", "", "", "", e])
    return path


class BestWindowTests(TestCase):
    def test_best_window_is_annualised_like_the_break_even(self):
        with tempfile.TemporaryDirectory() as d:
            estr = [1.0] * 12 + [4.0] * 12 + [2.0] * 12
            path = write_rates(d, estr, [0.5] * 36)
            result = rate_history.best_windows(path, horizons=(12, 24))
        best_year = result["series"]["estr"][0]
        self.assertEqual(best_year["from"], date(2021, 1, 1))
        self.assertAlmostEqual(best_year["rate"], round(backtest.realised([4.0] * 12), 2))
        self.assertGreater(best_year["rate"], 4.0)  # compounded, like an effective annual rate
        self.assertAlmostEqual(result["series"]["overnight"][1]["rate"], round(backtest.realised([0.5] * 24), 2))
        self.assertEqual((result["start"], result["end"]), (date(2020, 1, 1), date(2022, 12, 1)))

    def test_too_short_history_gives_no_figure(self):
        with tempfile.TemporaryDirectory() as d:
            path = write_rates(d, [3.0] * 10, [0.5] * 10)
            result = rate_history.best_windows(path, horizons=(12,))
        self.assertIsNone(result["series"]["estr"][0]["rate"])

    def test_missing_file_hides_the_table(self):
        self.assertIsNone(rate_history.best_windows(Path("/nonexistent/rates.csv")))

    def test_committed_series_loads(self):
        result = rate_history.best_windows()
        self.assertIsNotNone(result)
        self.assertEqual([c["months"] for c in result["series"]["estr"]], [12, 24, 36])
