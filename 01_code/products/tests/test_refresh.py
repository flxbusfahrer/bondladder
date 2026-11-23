"""Refresh of Bund prices, yield curve and €STR (products.refresh), offline: the downloads are stand-ins with the
real file formats (refresh_fixtures)."""
import json
import shutil
import tempfile
from datetime import date
from pathlib import Path

from django.test import SimpleTestCase, TestCase

from products import fetch as net
from products import loader, refresh
from products.models import Product, Snapshot
from products.tests import refresh_fixtures as fx

SNAPSHOT = loader.latest_dir()
TODAY = date(2026, 11, 22)
# The temporary "previous" snapshot gets a fixed name before TODAY. Using the committed folder's own name broke the
# tests once a real refresh had been committed on TODAY's date (03_input/products/2026-11-22): old and new folder
# then had the same name.
OLD_NAME = "2026-10-28"
DEMO_FILES = ("demo_fixed_deposits.csv", "demo_call_money.csv", "bunds.csv", "etfs.csv", "brokers.csv",
              "estr_ecb.csv", "yield_curve_bundesbank.csv", "swap_curve_estr_sample.csv", "SOURCES.md")


class FetchGuardTests(SimpleTestCase):
    def test_only_https_to_allowed_hosts(self):
        for url in ("http://www.bundesbank.de/x", "https://evil.example/x", "https://bundesbank.de.evil.example/x",
                    "file:///etc/passwd"):
            with self.assertRaises(net.FetchError, msg=url):
                net.fetch_bytes(url)  # refused before any network access
        net.check_url("https://api.statistiken.bundesbank.de/rest/data/BBSIS/x")

    def test_price_file_link_must_have_the_bundesbank_pattern(self):
        self.assertTrue(refresh.latest_price_file(fx.LISTING).endswith("/2026-11-excel-data.xlsx"))
        with self.assertRaises(refresh.RefreshError):
            refresh.latest_price_file('<a href="https://evil.example/2026-12-excel-data.xlsx">x</a>')

    def test_rejects_a_file_that_is_not_xlsx(self):
        with self.assertRaises(refresh.RefreshError):
            refresh.read_xlsx(b"not a zip file")


class ParseTests(SimpleTestCase):
    def test_rows_have_the_bunds_csv_schema_and_the_newest_prices(self):
        committed = fx.committed_bunds()
        with fx.offline(shift=0.1):
            bunds = refresh.fetch_bunds()
        self.assertEqual(bunds["as_of"], date(2026, 11, 20))  # the newest sheet
        rows = {r["isin"]: r for r in bunds["rows"]}
        self.assertEqual(len(rows), len(committed))  # the inflation-linked Bund is left out
        self.assertNotIn("DE0001030559", rows)
        old = committed[0]
        new = rows[old["isin"]]
        self.assertEqual(list(new), list(old))  # same columns, same order
        self.assertAlmostEqual(float(new["yield_pa"]), float(old["yield_pa"]) + 0.1, places=4)
        for column in ("product_id", "product_name", "coupon_pa", "price", "maturity_date", "interest_frequency",
                       "issuer", "platform", "source"):
            self.assertEqual(new[column], old[column], column)
        self.assertEqual(new["as_of"], "2026-11-20")

    def test_curve_and_estr(self):
        with fx.offline():
            curve, estr = refresh.fetch_curve(), refresh.fetch_estr()
        self.assertEqual(len(curve["points"]), 10)
        self.assertEqual({p["date"] for p in curve["points"]}, {"2026-11-20"})
        self.assertTrue(curve["points"][0]["series"].startswith("BBSIS.D.I.ZAR.ZI.EUR.S1311.B.A604.R01XX"))
        self.assertEqual((estr["date"], estr["value"]), (date(2026, 11, 20), "2.441"))


class RunTests(TestCase):
    def setUp(self):
        self.base = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.base)
        self.old = self.base / OLD_NAME
        self.old.mkdir()
        for name in DEMO_FILES:
            if (SNAPSHOT / name).exists():
                shutil.copy(SNAPSHOT / name, self.old / name)
        self.previous, _ = loader.load(self.base)

    def folders(self):
        return sorted(p.name for p in self.base.iterdir())

    def test_writes_a_new_snapshot_and_activates_it(self):
        with fx.offline(shift=0.1):
            info = refresh.run(self.base, today=TODAY)
        new = self.base / "2026-11-22"
        self.assertEqual(self.folders(), [OLD_NAME, "2026-11-22"])  # no temporary folder left
        for name in DEMO_FILES:  # every other file copied unchanged
            if name not in refresh.REFRESHED + ("SOURCES.md",) and (self.old / name).exists():
                self.assertEqual((new / name).read_bytes(), (self.old / name).read_bytes(), name)
        self.assertIn("## Refresh 2026-11-22", (new / "SOURCES.md").read_text(encoding="utf-8"))
        self.assertEqual(json.loads((new / "refresh.json").read_text())["bunds"]["as_of"], "2026-11-20")
        snapshot = info["snapshot"]
        self.assertTrue(info["created"] and snapshot.is_active)
        self.assertEqual(snapshot.as_of, TODAY)  # decision: the snapshot counts as of the refresh date
        self.assertEqual(float(snapshot.estr), 2.441)
        self.assertEqual(snapshot.curves.get(code="DE-GOV").points[0], [1.0, 2.98])
        bund = fx.committed_bunds()[0]
        self.assertAlmostEqual(float(Product.objects.get(snapshot=snapshot, product_id=bund["product_id"]).yield_pa),
                               float(bund["yield_pa"]) + 0.1, places=4)
        self.assertFalse(Snapshot.objects.filter(pk=self.previous.pk, is_active=True).exists())
        self.assertEqual(refresh.last_refresh(self.base)["folder"], "2026-11-22")

    def test_second_run_on_the_same_day_replaces_the_folder(self):
        with fx.offline(shift=0.1):
            refresh.run(self.base, today=TODAY)
        with fx.offline(shift=0.2):
            info = refresh.run(self.base, today=TODAY)
        self.assertEqual(self.folders(), [OLD_NAME, "2026-11-22"])
        self.assertEqual((self.base / "2026-11-22" / "SOURCES.md").read_text(encoding="utf-8")
                         .count("## Refresh 2026-11-22"), 1)
        self.assertEqual(info["copied_from"], "2026-11-22")

    def assert_nothing_changed(self):
        self.assertEqual(self.folders(), [OLD_NAME])
        self.assertTrue(Snapshot.objects.get(pk=self.previous.pk).is_active)

    def test_failed_checks_write_nothing(self):
        with fx.offline(limit=10), self.assertRaisesRegex(refresh.RefreshError, "only 10 Bunds"):
            refresh.run(self.base, today=TODAY)
        self.assert_nothing_changed()

    def test_old_data_are_refused(self):
        with fx.offline(), self.assertRaisesRegex(refresh.RefreshError, "within 10 days"):
            refresh.run(self.base, today=date(2026, 12, 15))
        self.assert_nothing_changed()

    def test_network_error_writes_nothing(self):
        with fx.offline():
            fx.responses()  # (built, but the listing page is missing below)
            with self.assertRaisesRegex(refresh.RefreshError, "Nothing was written"):
                from unittest import mock
                with mock.patch.object(refresh, "BBK_LISTING", "https://www.bundesbank.de/missing"):
                    refresh.run(self.base, today=TODAY)
        self.assert_nothing_changed()
