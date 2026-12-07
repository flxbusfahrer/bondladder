import csv
import json
import shutil
import tempfile
from datetime import date
from pathlib import Path
from unittest import skipUnless

from django.test import SimpleTestCase, TestCase

from products import eligibility as rules
from products import loader
from products.management.commands.build_demo_products import build_etfs
from products.models import Broker, Snapshot

PRODUCTS = loader.PRODUCTS_DIR
SNAPSHOT = loader.latest_dir()
RAW = PRODUCTS / "raw"


class IsinTests(SimpleTestCase):
    def test_check_digit(self):
        for isin in ("DE0001102416", "LU2780871401", "IE00B3BPCH51", "DE000BU22072"):
            self.assertTrue(loader.isin_ok(isin), isin)
        self.assertFalse(loader.isin_ok("DE0001102417"))  # wrong check digit
        self.assertFalse(loader.isin_ok("LU278087140"))  # too short


class EligibilityRuleTests(SimpleTestCase):
    base = dict(government_share=100.0, currency="EUR", ytm=3.4, avg_rating="A", bbb_or_below=20.0,
                exchanges="Börse Frankfurt;XETRA")

    def check(self, **changes):
        return rules.tm_etf_eligibility(**{**self.base, **changes})

    def test_government_target_maturity_rule(self):
        self.assertTrue(self.check()[0])
        self.assertFalse(self.check(bbb_or_below=55.0)[0])  # e.g. "Yield+" funds
        self.assertFalse(self.check(avg_rating="BBB+")[0])
        self.assertFalse(self.check(government_share=81.0)[0])
        self.assertFalse(self.check(ytm=None)[0])
        self.assertFalse(self.check(currency="USD")[0])
        ok, reason = self.check(exchanges="Euronext Paris")
        self.assertFalse(ok)
        self.assertIn("German exchange", reason)

    def test_money_market_rule(self):
        self.assertTrue(rules.mm_etf_eligibility(isin="LU0290358497", currency="EUR", exchanges="XETRA")[0])
        self.assertFalse(rules.mm_etf_eligibility(isin="IE0004L7EQG2", currency="EUR", exchanges="XETRA")[0])
        self.assertFalse(rules.mm_etf_eligibility(isin="FR0013346681", currency="EUR", exchanges="Euronext Paris")[0])

    def test_average_rating_from_buckets(self):
        self.assertEqual(rules.average_from_buckets(100, 0, 0, 0, 0), "AAA")
        self.assertEqual(rules.average_from_buckets(28.36, 5.95, 45.48, 20.21, 0), "A+")
        self.assertEqual(rules.average_from_buckets(0, 0, 0, 100, 0), "BBB")

    def test_share_classes_share_a_fund_id(self):
        self.assertEqual(rules.fund_id("Xtrackers II EUR Overnight Rate Swap UCITS ETF 1C"),
                         rules.fund_id("Xtrackers II EUR Overnight Rate Swap UCITS ETF 1C"))
        self.assertEqual(rules.fund_id("Amundi Fixed Maturity 2029 Euro Government Bond Broad UCITS ETF Acc"),
                         rules.fund_id("Amundi Fixed Maturity 2029 Euro Government Bond Broad UCITS ETF Dist"))


@skipUnless((RAW / f"etf_universe_{SNAPSHOT.name}.csv").exists(), "full ETF data is local only (not in git)")
class CommittedFlagsTests(SimpleTestCase):
    def test_committed_eligibility_matches_the_rule(self):
        universe = list(csv.DictReader((RAW / f"etf_universe_{SNAPSHOT.name}.csv").open(encoding="utf-8")))
        factsheets = json.loads((RAW / "issuers" / SNAPSHOT.name / "amundi_factsheets.json").read_text())
        factsheets = {k: v for k, v in factsheets.items() if "error" not in v}
        rebuilt = {r["isin"]: (r["eligible"], r["eligibility_reason"]) for r in build_etfs(universe, factsheets, SNAPSHOT.name)}
        committed = list(csv.DictReader((SNAPSHOT / "etfs.csv").open(encoding="utf-8")))
        self.assertEqual({r["isin"]: (r["eligible"], r["eligibility_reason"]) for r in committed}, rebuilt)
        self.assertTrue(all(r["eligibility_as_of"] == SNAPSHOT.name for r in committed))


class LoaderTests(TestCase):
    """Runs against a copy of the committed demo files (works on a fresh clone)."""

    def setUp(self):
        self.base = Path(tempfile.mkdtemp())
        self.folder = self.base / SNAPSHOT.name
        self.folder.mkdir()
        for name in ("demo_fixed_deposits.csv", "demo_call_money.csv", "bunds.csv", "etfs.csv", "brokers.csv", "estr_ecb.csv",
                     "yield_curve_bundesbank.csv", "swap_curve_estr_sample.csv"):
            shutil.copy(SNAPSHOT / name, self.folder / name)

    def tearDown(self):
        shutil.rmtree(self.base)

    def test_loads_demo_subset_idempotently(self):
        snapshot, created = loader.load(self.base)
        self.assertTrue(created)
        self.assertEqual(snapshot.kind, "demo")
        self.assertTrue(snapshot.is_active)
        self.assertGreater(snapshot.products.filter(type="fixed_deposit").count(), 20)
        self.assertTrue(snapshot.products.filter(type="tm_etf", eligible=True).exists())
        tr = Broker.objects.get(name="Trade Republic")
        self.assertGreater(tr.cash_rate, 0)  # every broker offers interest on cash (sample conditions flagged)
        self.assertTrue(tr.verified)  # conditions checked against the price lists (7 Dec 2026)
        self.assertEqual(tr.sample_fields, "")
        ois = snapshot.curves.get(code="EUR-OIS")  # sample €STR swap curve (optional file)
        self.assertEqual((ois.quote_type, len(ois.points)), ("ois", 11))
        curve = snapshot.curves.get(code="DE-GOV")
        self.assertEqual((len(curve.points), curve.quote_type, curve.coupon_frequency), (10, "par", 1))
        self.assertEqual(curve.short_rate, snapshot.estr)
        again, created = loader.load(self.base)
        self.assertFalse(created)
        self.assertEqual(again.pk, snapshot.pk)

    def test_bonus_end_date_is_loaded(self):
        path = self.folder / "demo_call_money.csv"
        rows = list(csv.DictReader(path.open(encoding="utf-8")))
        rows[0].update(promo_yield_pa="5", promo_months="", promo_until="2027-02-01")
        with path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        snapshot, _ = loader.load(self.base)
        product = snapshot.products.get(product_id=rows[0]["product_id"])
        self.assertEqual((product.promo_yield_pa, product.promo_until), (5, date(2027, 2, 1)))

    def test_invalid_rows_are_skipped_with_a_reason(self):
        path = self.folder / "demo_call_money.csv"
        rows = list(csv.DictReader(path.open(encoding="utf-8")))
        rows[0]["yield_pa"] = "25"
        rows[1]["product_id"] = rows[2]["product_id"]
        with path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        snapshot, _ = loader.load(self.base)
        reasons = {s["reason"] for s in snapshot.report["skipped"]}
        self.assertTrue(any("outside" in r for r in reasons))
        self.assertIn("duplicate product_id", reasons)

    def test_large_row_count_change_blocks_the_snapshot(self):
        first, _ = loader.load(self.base)
        path = self.folder / "demo_fixed_deposits.csv"
        lines = path.read_text(encoding="utf-8").splitlines()
        path.write_text("\n".join(lines[:5]) + "\n", encoding="utf-8")
        second, created = loader.load(self.base)
        self.assertTrue(created)
        self.assertIn("blocked", second.report)
        self.assertFalse(second.is_active)
        self.assertTrue(Snapshot.objects.get(pk=first.pk).is_active)
        # Loading the same (blocked) files again, e.g. at the next app start, must not activate them.
        again, created = loader.load(self.base)
        self.assertFalse(created)
        self.assertEqual(again.pk, second.pk)
        self.assertFalse(Snapshot.objects.get(pk=second.pk).is_active)
        self.assertTrue(Snapshot.objects.get(pk=first.pk).is_active)

    def test_locked_brokers_are_not_overwritten(self):
        loader.load(self.base)
        Broker.objects.filter(name="Trade Republic").update(cash_rate=9, locked=True)
        loader.load(self.base)
        self.assertEqual(Broker.objects.get(name="Trade Republic").cash_rate, 9)
