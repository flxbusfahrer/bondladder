from unittest import TestCase

from planner import backtest


def month(i):
    return f"{2022 + i // 12}-{i % 12 + 1:02d}"


def rates(n=30, overnight=1.0, estr=2.0, td_1y=3.0, td_1_2y=3.2, bund_1y=2.5, bund_2y=2.6):
    return [{"month": month(i), "overnight": overnight, "td_1y": td_1y, "td_1_2y": td_1_2y,
             "bund_1y": bund_1y, "bund_2y": bund_2y, "estr": estr} for i in range(n)]


class BacktestTests(TestCase):
    def test_realised_floating_rate(self):
        self.assertAlmostEqual(backtest.realised([3.0] * 12), (1.0025 ** 12 - 1) * 100, places=6)

    def test_spreads_per_start_month(self):
        results = backtest.run(rates())
        twelve = [r for r in results if r["horizon"] == 12]
        self.assertEqual(len(twelve), 30 - 12 + 1)
        first = twelve[0]
        self.assertAlmostEqual(first["deposit_vs_estr"], 3.0 - backtest.realised([2.0] * 12), places=3)
        self.assertAlmostEqual(first["deposit_vs_overnight"], 3.0 - backtest.realised([1.0] * 12), places=3)

    def test_locking_loses_when_rates_rise(self):
        data = rates()
        for i, m in enumerate(data):
            m["estr"] = 1.0 + 0.5 * i  # floating rate rises from 1 % to 6.5 % within the year
        first = backtest.run(data)[0]
        self.assertAlmostEqual(first["deposit_vs_estr"], 3.0 - backtest.realised([1.0 + 0.5 * i for i in range(12)]), 3)
        self.assertLess(first["deposit_vs_estr"], 0)

    def test_summary_shares_and_tax(self):
        summary = backtest.summarise(backtest.run(rates()), rates())
        block = summary["horizons"]["12"]["all"]["deposit_vs_estr"]
        self.assertEqual(block["share_above_kill_gross"], 100)  # ≈ +0.98 pp
        self.assertEqual(block["share_above_kill_taxed"], 100)  # ≈ +0.72 pp
        tight = backtest.summarise(backtest.run(rates(td_1y=2.4)), rates(td_1y=2.4))["horizons"]["12"]["all"]
        self.assertEqual(tight["deposit_vs_estr"]["share_above_kill_gross"], 100)  # ≈ +0.38 pp
        self.assertEqual(tight["deposit_vs_estr"]["share_above_kill_taxed"], 0)  # ≈ +0.28 pp
