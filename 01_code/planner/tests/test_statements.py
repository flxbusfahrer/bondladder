import io
import zipfile
from datetime import date
from decimal import Decimal as D

from django.test import SimpleTestCase

from planner.statements import parsing, samples
from planner.statements.categorize import categorize
from planner.statements.estimate import Tx, estimate, full_months

END = date(2026, 10, 20)
TXS = samples.generate(END)


def parse(name, data):
    table = parsing.read_table(name, data)
    return parsing.parse_rows(table, parsing.detect_mapping(table.header))


class ParsingTests(SimpleTestCase):
    def test_all_sample_formats_give_the_same_transactions(self):
        results = {}
        for name, writer in samples.WRITERS.items():
            rows, _ = parse(name, writer(TXS))
            results[name] = sorted((r.date, r.amount) for r in rows)
        expected = sorted((t.date, t.amount) for t in TXS if not t.pending)
        for name, got in results.items():
            self.assertEqual(got, expected, name)

    def test_pending_rows_skipped(self):
        rows, skipped = parse("dkb.csv", samples.dkb_style(TXS))
        self.assertEqual(skipped, 1)
        self.assertNotIn(END, [r.date for r in rows])

    def test_amounts(self):
        cases = {"1.234,56": D("1234.56"), "-12,50": D("-12.50"), "12,50-": D("-12.50"), "−3,00 €": D("-3.00"),
                 "1,234.56": D("1234.56"), "45.10": D("45.10"), "1.000": D("1000.00"), 12.5: D("12.50"), "": None, "abc": None}
        for raw, expected in cases.items():
            self.assertEqual(parsing.parse_amount(raw), expected, raw)

    def test_dates(self):
        self.assertEqual(parsing.parse_date("05.03.26"), date(2026, 3, 5))
        self.assertEqual(parsing.parse_date(46000), date(2025, 12, 9))  # Excel serial number
        self.assertIsNone(parsing.parse_date("Kontostand"))

    def test_masking_removes_iban_and_long_numbers_and_counterparty_is_not_stored(self):
        rows, _ = parse("s.csv", samples.sparkasse_style(TXS))
        stored = " ".join(r.description for r in rows)
        self.assertNotIn("DE89370400440532013000", stored)
        self.assertNotIn("987654321", stored)
        self.assertNotIn("Studierendenwerk", stored)  # counterparty column: only used for matching
        self.assertIn("studierendenwerk", rows[0].match_text + " ".join(r.match_text for r in rows))
        self.assertEqual(parsing.mask("IBAN DE89 3704 0044 0532 0130 00 ok"), "IBAN [IBAN] ok")

    def test_rejects_old_xls_oversize_and_unknown(self):
        with self.assertRaisesMessage(parsing.StatementError, ".xls"):
            parsing.read_table("a.xls", b"\xd0\xcf\x11\xe0" + b"0" * 100)
        with self.assertRaisesMessage(parsing.StatementError, "2 MB"):
            parsing.read_table("a.csv", b"x" * (parsing.MAX_BYTES + 1))
        with self.assertRaises(parsing.StatementError):
            parsing.read_table("a.csv", b"just some text\nwithout a table\n")

    def test_unknown_header_needs_mapping(self):
        table = parsing.read_table("a.csv", "When;What;How much;Note\n01.02.2026;Coffee;-3,20;x\n".encode())
        self.assertIsNone(parsing.detect_mapping(table.header))
        self.assertEqual(table.header, ["When", "What", "How much", "Note"])

    def test_zip_bomb_rejected_before_openpyxl(self):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("xl/huge.xml", b"0" * (20 * 1024 * 1024))
        with self.assertRaisesMessage(parsing.StatementError, "unusually large"):
            parsing.read_table("bomb.xlsx", buffer.getvalue())

    def test_formula_without_cached_value_rejected(self):
        from openpyxl import Workbook

        wb = Workbook()
        ws = wb.active
        ws.append(["Buchungsdatum", "Verwendungszweck", "Betrag"])
        ws.append([date(2026, 1, 5), "Miete", -450])
        ws.append([date(2026, 1, 6), "Summe", "=SUM(C2:C2)"])  # openpyxl saves no cached result
        buffer = io.BytesIO()
        wb.save(buffer)
        with self.assertRaisesMessage(parsing.StatementError, "formulas"):
            parsing.read_table("f.xlsx", buffer.getvalue())


class CategorizeTests(SimpleTestCase):
    def test_rules(self):
        cases = [
            ("lastschrift netflix abo", -13, "subscriptions"),
            ("espresso bar", -3, "other"),  # "esso" must not match inside "espresso"
            ("haftpflichtversicherung", -5, "insurance"),
            ("sparplan etf musterbroker", -100, "savings"),
            ("sparplan etf musterbroker", 100, "transfer"),
            ("amazon erstattung", 20, "other_income"),
            ("gehalt 05/2026", 1100, "salary"),
            ("umbuchung auf eigenes konto", -200, "transfer"),
            ("rewe markt einkauf", -30, "groceries"),
        ]
        for text, amount, expected in cases:
            self.assertEqual(categorize(text, amount), expected, text)


class EstimateTests(SimpleTestCase):
    def txs(self):
        rows, _ = parse("s.csv", samples.sparkasse_style(TXS))
        return [Tx(r.date, r.amount, categorize(r.match_text, r.amount), one_off="Flug" in r.description) for r in rows]

    def test_full_months(self):
        self.assertEqual(full_months(date(2026, 4, 3), date(2026, 6, 28)), [date(2026, 4, 1), date(2026, 5, 1), date(2026, 6, 1)])
        self.assertEqual(full_months(date(2026, 4, 10), date(2026, 6, 20)), [date(2026, 5, 1)])

    def test_salary_shift_median_and_conservative_suggestion(self):
        result = estimate(self.txs(), savings_continue=False)
        self.assertEqual(result.salary_day, 28)
        self.assertTrue(all(m.income == D("1400") for m in result.months))  # salary + support, every month
        self.assertTrue(result.enough_data)
        self.assertLessEqual(result.suggested, result.median)
        self.assertEqual(result.suggested % 10, 0)

    def test_continuing_savings_plan_reduces_free_cash_flow(self):
        stop = estimate(self.txs(), savings_continue=False)
        go_on = estimate(self.txs(), savings_continue=True)
        self.assertEqual(stop.median - go_on.median, D("100"))
        self.assertEqual(stop.savings_seen, D("100"))

    def test_one_offs_and_transfers_ignored(self):
        with_flight = estimate([Tx(t.date, t.amount, t.category) for t in self.txs()], savings_continue=False)
        without = estimate(self.txs(), savings_continue=False)
        self.assertLess(with_flight.low, without.low)

    def test_too_few_months(self):
        txs = [Tx(date(2026, 5, 1), D("1000"), "salary"), Tx(date(2026, 6, 29), D("-10"), "other")]
        self.assertFalse(estimate(txs, False).enough_data)
