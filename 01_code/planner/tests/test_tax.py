from datetime import date
from unittest import TestCase

from planner import tax
from planner.tax import IncomeEvent, TaxProfile


def ev(day, amount, inst="Bank A", auto=True, source="r1", kind="interest", firm=True):
    return IncomeEvent(day, amount, inst, auto, source, kind, firm)


class RateTests(TestCase):
    def test_flat_tax_with_soli_and_church_tax(self):
        self.assertAlmostEqual(tax.flat_rate(0), 0.26375, places=6)
        # §32d(1) EStG: income tax = e / (4 + k); church tax k and Soli 5.5 % on top.
        self.assertAlmostEqual(tax.flat_rate(8), 0.27819, places=4)
        self.assertAlmostEqual(tax.flat_rate(9), 0.27995, places=4)

    def test_modes(self):
        self.assertEqual(TaxProfile(mode=tax.NV_CERTIFICATE).rate, 0.0)
        self.assertAlmostEqual(TaxProfile(mode=tax.PERSONAL_RATE, personal_rate=15).rate, 0.15)
        # Günstigerprüfung only helps if the personal rate is lower than the flat tax.
        self.assertAlmostEqual(TaxProfile(mode=tax.PERSONAL_RATE, personal_rate=40).rate, 0.26375, places=6)

    def test_allowance_used_elsewhere(self):
        self.assertEqual(TaxProfile(allowance=1000, used_elsewhere=300).available_allowance, 700)
        self.assertEqual(TaxProfile(allowance=1000, used_elsewhere=1300).available_allowance, 0)


class AssessTests(TestCase):
    def test_lump_year_example(self):
        """€20k in a 3-year deposit at 3.75 %: paid at maturity vs paid annually (plan §3b)."""
        lump = 20000 * (1.0375 ** 3 - 1)
        report = tax.assess([ev(date(2029, 10, 28), lump)], TaxProfile())
        self.assertAlmostEqual(lump, 2335.4, places=1)
        self.assertAlmostEqual(report.total_tax, (lump - 1000) * 0.26375, places=2)
        self.assertAlmostEqual(report.total_tax, 352.2, places=1)

        annual = [ev(date(y, 10, 28), 750) for y in (2027, 2028, 2029)]
        self.assertEqual(tax.assess(annual, TaxProfile()).total_tax, 0)

    def test_allowance_applies_per_year_and_negative_income_offsets(self):
        events = [ev(date(2027, 3, 1), 1200), ev(date(2027, 1, 5), -100, kind="accrued_paid"), ev(date(2028, 1, 1), 900)]
        report = tax.assess(events, TaxProfile())
        y2027, y2028 = report.years
        self.assertAlmostEqual(y2027.taxable, 100)
        self.assertAlmostEqual(y2027.tax, 100 * 0.26375)
        self.assertEqual(y2028.tax, 0)
        self.assertAlmostEqual(y2028.allowance_left, 100)

    def test_tax_is_attributed_to_sources_by_positive_income(self):
        events = [ev(date(2027, 5, 1), 1500, source="a"), ev(date(2027, 6, 1), 500, source="b")]
        report = tax.assess(events, TaxProfile())
        total = 1000 * 0.26375
        self.assertAlmostEqual(report.tax_by_source["a"], total * 0.75)
        self.assertAlmostEqual(report.tax_by_source["b"], total * 0.25)

    def test_fsa_split_covers_auto_income_within_allowance(self):
        events = [ev(date(2027, 12, 31), 433.2, "Bank A"), ev(date(2027, 12, 31), 120, "Broker B"),
                  ev(date(2027, 12, 31), 700, "Foreign bank", auto=False)]
        report = tax.assess(events, TaxProfile())
        lines = {l.institution: l.suggested for l in report.fsa[2027]}
        self.assertEqual(lines, {"Bank A": 440, "Broker B": 120})  # rounded up to €10
        self.assertLessEqual(sum(lines.values()), 1000)
        self.assertEqual(report.tax_return_items[2027], {"Foreign bank": 700})
        self.assertTrue(report.needs_tax_return)

    def test_fsa_split_never_exceeds_the_allowance(self):
        events = [ev(date(2027, 12, 31), 800, "A", firm=False), ev(date(2027, 12, 31), 600, "B")]
        lines = tax.assess(events, TaxProfile()).fsa[2027]
        self.assertEqual([(l.institution, l.suggested) for l in lines], [("B", 600), ("A", 400)])  # firm first

    def test_incremental_tax(self):
        existing = [ev(date(2027, 6, 1), 950)]
        self.assertAlmostEqual(tax.incremental_tax(existing, [ev(date(2027, 7, 1), 100)], TaxProfile()), 50 * 0.26375)
        self.assertEqual(tax.incremental_tax(existing, [ev(date(2028, 7, 1), 100)], TaxProfile()), 0)


class VorabpauschaleTests(TestCase):
    def test_basisertrag_is_70_percent_of_basiszins(self):
        self.assertAlmostEqual(tax.vorabpauschale(2026, 10000, 10330), 10000 * 0.032 * 0.7)  # €224

    def test_capped_at_actual_increase(self):
        self.assertAlmostEqual(tax.vorabpauschale(2026, 10000, 10100), 100)
        self.assertEqual(tax.vorabpauschale(2026, 10000, 9900), 0)

    def test_reduced_by_twelfths_in_purchase_year(self):
        # Bought in November: the 10 full months January–October don't count.
        self.assertAlmostEqual(tax.vorabpauschale(2026, 10000, 10330, months_before_purchase=10), 224 * 2 / 12)

    def test_distributions_reduce_it(self):
        self.assertEqual(tax.vorabpauschale(2026, 10000, 10000, distributions=330), 0)
        self.assertAlmostEqual(tax.vorabpauschale(2026, 10000, 10100, distributions=100), 100)
