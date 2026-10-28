import ast
import csv
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from unittest import TestCase

from planner import engine, tax, valuation as val
from planner.engine import BUND, CALL_MONEY, FIXED_DEPOSIT, LIQUID, LOCKED, MM_ETF, SEMI_LIQUID, TM_ETF
from planner.optimizer import BrokerQuote, Market, Preferences, Quote, build_ladder

TODAY = date(2026, 10, 28)
D = Decimal
CURVE = ((1, 2.95), (2, 3.08), (3, 3.12), (4, 3.14), (5, 3.17))

CM = Quote("cm", CALL_MONEY, "Tagesgeld", "Hub Bank", country="DE", rating="AAA", insured=True,
           insurance_limit=100000, yield_pa=3.0, payouts_per_year=1, tax_auto="yes")
FD12 = Quote("fd12", FIXED_DEPOSIT, "Festgeld 12M", "Raisin Partner NL", platform="Raisin", country="NL", rating="AAA",
             insured=True, insurance_limit=100000, yield_pa=3.6, term_months=12, tax_auto="no", min_amount=500)
FD24 = Quote("fd24", FIXED_DEPOSIT, "Festgeld 24M", "German Bank", country="DE", rating="AAA", insured=True,
             insurance_limit=100000, yield_pa=3.7, term_months=24, tax_auto="yes", min_amount=1000)
FD24_BBB = Quote("fd24bbb", FIXED_DEPOSIT, "Festgeld 24M", "Italian Bank", country="IT", rating="BBB+", insured=True,
                 insurance_limit=100000, yield_pa=4.5, term_months=24, tax_auto="no")
BUND_28 = Quote("bund28", BUND, "DBR 1 08/15/28", "Bundesrepublik Deutschland", platform="exchange", country="DE",
                rating="AAA", yield_pa=3.1, maturity=date(2028, 8, 15), coupon_pa=1.0, price=96.5, tax_auto="yes")
ETF_28 = Quote("etf28", TM_ETF, "Gov Broad 2028", "Amundi", platform="exchange", yield_pa=3.4, ter_pa=0.09,
               maturity=date(2028, 12, 31), accumulating=True, avg_rating="A", fund_id="gb28", tax_auto="yes",
               duration=1.6)
ETF_28_DIST = Quote("etf28d", TM_ETF, "Gov Broad 2028 Dist", "Amundi", platform="exchange", yield_pa=3.4, ter_pa=0.09,
                    maturity=date(2028, 12, 31), accumulating=False, avg_rating="A", fund_id="gb28", tax_auto="yes",
                    duration=1.6)
ETF_BAD = Quote("etfbad", TM_ETF, "Yield+ 2028", "Amundi", platform="exchange", yield_pa=6.0, ter_pa=0.09,
                maturity=date(2028, 12, 31), accumulating=True, avg_rating="BBB+", eligible=False, tax_auto="yes")
MM = Quote("mm", MM_ETF, "Overnight", "Xtrackers", platform="exchange", ter_pa=0.1, accumulating=True,
           replication="synthetic", tax_auto="yes")
BROKER_A = BrokerQuote("Broker A", fee_fixed=1.0, cash_rate=2.5, cash_cap=50000)
BROKER_FREE = BrokerQuote("Broker Free", fee_fixed=0.0, cash_rate=1.0)
ALL = (CM, FD12, FD24, FD24_BBB, BUND_28, ETF_28, ETF_28_DIST, ETF_BAD, MM)


def market(*quotes, brokers=(BROKER_A, BROKER_FREE), estr=2.4):
    return Market(tuple(quotes), tuple(brokers), TODAY, estr, "demo", CURVE)


def goal(name="Goal", amount=10000, earliest=date(2028, 10, 1), liquidity=LOCKED, priority=1, gid=1):
    return engine.Goal(name, D(amount), earliest, earliest, liquidity, priority, gid)


def run(goals, m, prefs=Preferences(), profile=tax.TaxProfile(), capital=20000, monthly=0, cashflows=()):
    return build_ladder(goals, engine.Budget(D(monthly), D(capital)), list(cashflows), m, prefs, profile, TODAY)


def ids(ladder):
    return {r.quote.id for r in ladder.rungs if r.quote}


class EligibilityTests(TestCase):
    def test_liquid_goal_only_gets_cash_or_money_market(self):
        ladder = run([goal(liquidity=LIQUID, earliest=None)], market(*ALL))
        self.assertTrue(ladder.rungs)
        for rung in ladder.rungs:
            self.assertIn(rung.option.type, {CALL_MONEY, MM_ETF, None})

    def test_semi_liquid_goal_never_gets_fixed_deposits(self):
        for rung in run([goal(liquidity=SEMI_LIQUID)], market(*ALL)).rungs:
            self.assertNotEqual(rung.option.type, FIXED_DEPOSIT)

    def test_every_rung_matures_by_the_earliest_date(self):
        for liquidity in (SEMI_LIQUID, LOCKED):
            g = goal(liquidity=liquidity, earliest=date(2028, 9, 1))
            for rung in run([g], market(*ALL), monthly=300).rungs:
                if rung.maturity:
                    self.assertLessEqual(rung.maturity, g.earliest_date)

    def test_rating_floor_and_ineligible_etfs(self):
        found = ids(run([goal(earliest=date(2029, 6, 1))], market(*ALL), Preferences(hurdle=0)))
        self.assertNotIn("fd24bbb", found)  # 4.5 % but BBB+
        self.assertNotIn("etfbad", found)
        relaxed = Quote(**{**FD24_BBB.__dict__, "rating": "A-"})
        self.assertIn("fd24bbb", ids(run([goal(earliest=date(2029, 6, 1))], market(CM, relaxed, FD24), Preferences(hurdle=0))))

    def test_share_class_preference(self):
        prefs = Preferences(share_class="dist", my_brokers=frozenset({"Broker Free"}))
        found = ids(run([goal(liquidity=SEMI_LIQUID, earliest=date(2029, 3, 1))], market(CM, ETF_28, ETF_28_DIST), prefs))
        self.assertNotIn("etf28", found)


class BrokerTests(TestCase):
    def test_every_broker_trades_every_product_cheapest_existing_wins(self):
        for brokers in ({"Broker A"}, {"Broker Free"}, {"Broker A", "Broker Free"}):
            ladder = run([goal(liquidity=SEMI_LIQUID, earliest=date(2029, 3, 1))], market(ETF_28),
                         Preferences(my_brokers=frozenset(brokers)))
            etf = [r for r in ladder.rungs if r.option.type == TM_ETF]
            self.assertTrue(etf, brokers)
            self.assertEqual(etf[0].option.broker.name, "Broker Free" if "Broker Free" in brokers else "Broker A")

    def test_broker_call_money_wins_at_an_existing_account(self):
        # Bank call money pays 3.0 % but needs a new account; Broker A pays 2.5 % on cash and the user has it.
        g = goal(liquidity=LIQUID, earliest=None, amount=2000)
        ladder = run([g], market(CM), Preferences(my_brokers=frozenset({"Broker A"})), capital=2000)
        self.assertEqual(ladder.rungs[0].quote.id, "cash-Broker A")
        self.assertEqual(ladder.accounts_new, [])
        bank = run([g], market(CM), Preferences(my_brokers=frozenset({"Broker A"}), hurdle=0), capital=2000)
        self.assertEqual(bank.rungs[0].quote.id, "cm")

    def test_broker_cash_cap_is_respected(self):
        small_cap = BrokerQuote("Broker A", fee_fixed=1.0, cash_rate=3.5, cash_cap=1000)
        ladder = run([goal(liquidity=LIQUID, earliest=None, amount=3000)], market(CM, brokers=(small_cap,)),
                     Preferences(my_brokers=frozenset({"Broker A"}), hurdle=0), capital=3000)
        at_broker = sum(r.amount for r in ladder.rungs if r.quote and r.quote.id == "cash-Broker A")
        self.assertLessEqual(at_broker, 1000.01)
        self.assertTrue(ladder.goals[0].on_track)


class SizingAndAccountsTests(TestCase):
    def test_rung_is_sized_to_reach_the_goal(self):
        plan = run([goal(amount=10000)], market(*ALL)).goals[0]
        self.assertTrue(plan.on_track)
        self.assertAlmostEqual(plan.value, 10000, delta=1.0)
        self.assertLess(sum(r.amount for r in plan.rungs if r.tranche.kind != "reinvest"), 10000)

    def test_below_minimum_rung_stays_in_call_money(self):
        ladder = run([goal(amount=10000)], market(*ALL), capital=200)
        # €200 < €250 minimum rung: cash only (call money, or the current account if a new account doesn't pay off).
        self.assertTrue({r.option.type for r in ladder.goals[0].rungs} <= {CALL_MONEY, None})

    def test_new_account_hurdle(self):
        g = goal(amount=1035, earliest=date(2027, 11, 15))
        prefs = Preferences(my_brokers=frozenset({"Broker A"}))
        small = run([g], market(FD12), prefs, capital=1100)
        self.assertNotEqual(small.goals[0].rungs[0].quote.id, "fd12")
        self.assertIn("hurdle", small.goals[0].rungs[0].why)
        self.assertEqual(run([g], market(FD12), Preferences(my_brokers=frozenset({"Broker A"}), hurdle=0),
                             capital=1100).goals[0].rungs[0].quote.id, "fd12")

    def test_account_cap(self):
        ladder = run([goal()], market(*ALL), Preferences(max_accounts=1, my_brokers=frozenset({"Broker A"})))
        self.assertEqual(ladder.accounts_new, [])
        self.assertTrue(all(not r.option.new_account for r in ladder.rungs))

    def test_deposit_insurance_cap_per_bank(self):
        big = Quote(**{**FD24.__dict__, "max_amount": None})
        ladder = run([goal("A", 70000, gid=1), goal("B", 70000, gid=2)], market(CM, big), Preferences(hurdle=0),
                     capital=150000)
        self.assertLessEqual(sum(r.amount for r in ladder.rungs if r.quote and r.quote.issuer == "German Bank"), 100000.01)

    def test_after_tax_sizing(self):
        profile = tax.TaxProfile(used_elsewhere=1000)  # no allowance left: everything is taxed
        plan = run([goal(amount=20000, earliest=date(2029, 10, 1))], market(*ALL), profile=profile, capital=30000).goals[0]
        self.assertGreater(plan.tax, 100)
        self.assertTrue(plan.on_track)
        self.assertGreaterEqual(plan.after_tax, 20000 - 0.5)


class FundingTests(TestCase):
    def test_higher_priority_is_protected_but_earliest_deadline_goes_first(self):
        nice = goal("Nice", 5000, date(2027, 6, 1), priority=3, gid=1)
        essential = goal("Essential", 5000, date(2028, 6, 1), priority=1, gid=2)
        ladder = run([nice, essential], market(CM), capital=5000)
        by_name = {p.goal.name: p for p in ladder.goals}
        self.assertTrue(by_name["Essential"].on_track)
        self.assertFalse(by_name["Nice"].on_track)
        # Plenty of money: the earlier goal is funded first (EDF), both on track.
        rich = run([nice, essential], market(CM), capital=20000)
        self.assertTrue(all(p.on_track for p in rich.goals))

    def test_uncertain_income_never_funds_essential_goals_or_payments(self):
        bonus = engine.Cashflow(date(2026, 12, 15), D(3000), "Bonus", certain=False)
        holiday = engine.Cashflow(date(2027, 6, 1), D(-1000), "Holiday")
        essential = goal("Essential", 3000, date(2028, 6, 1), priority=1, gid=1)
        nice = goal("Nice", 1500, date(2028, 6, 1), priority=3, gid=2)
        ladder = run([essential, nice], market(CM), capital=0, cashflows=[bonus, holiday])
        for plan in ladder.reserves + [p for p in ladder.goals if p.goal.priority <= 1]:
            self.assertFalse(any(r.tranche.label == "Bonus" for r in plan.rungs), plan.goal.name)
        self.assertTrue(any(r.tranche.label == "Bonus" for r in ladder.goals[1].rungs))

    def test_planned_income_is_fully_allocated(self):
        bonus = engine.Cashflow(date(2026, 12, 15), D(800), "Bonus")
        ladder = run([goal(amount=500, earliest=date(2027, 12, 1))], market(CM), capital=0, cashflows=[bonus])
        used = sum(r.amount for r in ladder.rungs if r.tranche.label == "Bonus")
        free = sum(a for _, label, a in ladder.free if label == "Bonus")
        self.assertAlmostEqual(used + free, 800, places=2)

    def test_planned_payment_is_guaranteed_without_floating_interest(self):
        holiday = engine.Cashflow(date(2027, 6, 25), D(-900), "Holiday")
        ladder = run([goal(amount=1000)], market(*ALL), capital=5000, cashflows=[holiday])
        reserve = ladder.reserves[0]
        self.assertTrue(reserve.on_track)
        self.assertAlmostEqual(reserve.guaranteed, 900, places=2)  # call money counts at 0 %
        self.assertGreaterEqual(reserve.expected, reserve.guaranteed)
        for r in reserve.rungs:
            self.assertNotIn(r.option.type, {TM_ETF, MM_ETF})
            self.assertLessEqual(r.end, date(2027, 6, 25) - timedelta(days=7))

    def test_ledger_never_negative(self):
        cashflows = [engine.Cashflow(date(2026, 12, 15), D(800), "Bonus"),
                     engine.Cashflow(date(2027, 6, 25), D(-900), "Holiday")]
        goals = [goal("Buffer", 2000, None, LIQUID, 1, 1), goal("Master", 8000, date(2028, 8, 28), LOCKED, 1, 2),
                 goal("Car", 6000, date(2030, 4, 30), SEMI_LIQUID, 3, 3)]
        ladder = run(goals, market(*ALL), capital=3000, monthly=300, cashflows=cashflows)
        self.assertTrue(ladder.ledger_ok)
        self.assertGreaterEqual(min(balance for *_, balance in ladder.ledger), -0.5)

    def test_monthly_saving_needed_closes_the_gap(self):
        g = goal("Trip", 6000, date(2028, 10, 28))
        short = run([g], market(CM), capital=0, monthly=100)
        self.assertFalse(short.goals[0].on_track)
        extra = short.monthly_needed_all
        self.assertGreater(extra, 0)
        fixed = run([g], market(CM), capital=0, monthly=100 + extra + 0.01)
        self.assertTrue(fixed.goals[0].on_track)

    def test_early_maturity_is_reinvested(self):
        plan = run([goal(amount=10000, earliest=date(2029, 6, 1))], market(CM, FD12), Preferences(hurdle=0)).goals[0]
        parents = [r for r in plan.rungs if r.reinvested_into]
        self.assertTrue(parents)
        child = next(r for r in plan.rungs if r.key == parents[0].reinvested_into)
        self.assertEqual(child.tranche.kind, "reinvest")
        self.assertEqual(child.start, val.add_business_days(parents[0].maturity, 2))
        self.assertEqual(child.status, "planned")


class AlternativesTests(TestCase):
    def test_alternatives_are_distinct_and_explained(self):
        plan = run([goal(amount=10000, earliest=date(2029, 6, 1))], market(*ALL)).goals[0]
        rung = plan.rungs[0]
        alts = [a for a in rung.alternatives if not a.best_of_type]
        self.assertLessEqual(len(alts), 5)
        self.assertEqual(len({a.label for a in rung.alternatives}), len(rung.alternatives))
        for a in rung.alternatives:
            self.assertNotEqual(a.provider, "Current account")
            if a.difference > 0.005:
                self.assertTrue("hurdle" in a.reason or "limit" in a.reason or "equal" in a.reason, a.reason)

    def test_break_even_equals_parking_at_that_rate(self):
        plan = run([goal(amount=10000, earliest=date(2028, 10, 1))], market(*ALL), Preferences(hurdle=0)).goals[0]
        rung = next(r for r in plan.rungs if r.break_even is not None)
        parked = rung.amount * (1 + rung.break_even / 100) ** val.years(rung.start, rung.end)
        self.assertAlmostEqual(parked, rung.end_value, places=2)


class ValuationTests(TestCase):
    ctx = val.Context(TODAY, val.Cash(0.03, "Hub", True), val.Curve(CURVE), 2.4)

    def test_fixed_deposit_annual_interest_then_cash(self):
        v = val.fixed_deposit(FD12, 10000, TODAY, date(2028, 1, 28), self.ctx, "s")
        self.assertEqual(v.maturity, date(2027, 10, 28))
        self.assertAlmostEqual(v.value_at_maturity, 10360, places=2)
        self.assertAlmostEqual(v.end_value, 10360 * 1.03 ** (92 / 365), places=2)
        interest = [e for e in v.events if e.institution == FD12.tax_institution]
        self.assertAlmostEqual(sum(e.amount for e in interest), 360, places=2)
        self.assertFalse(interest[0].auto_tax)

    def test_effective_rate_basis_is_converted(self):
        monthly = Quote(**{**FD24.__dict__, "payouts_per_year": 12, "accumulating": True})
        nominal = val.fixed_deposit(monthly, 10000, TODAY, date(2028, 10, 28), self.ctx, "s")
        effective = val.fixed_deposit(replace_q(monthly, rate_basis="effective"), 10000, TODAY, date(2028, 10, 28),
                                      self.ctx, "s")
        self.assertAlmostEqual(effective.value_at_maturity, 10000 * 1.037 ** (731 / 365), places=1)  # incl. 29 Feb 2028
        self.assertGreater(nominal.value_at_maturity, effective.value_at_maturity)

    def test_bund_accrued_interest_is_negative_income_at_t_plus_2(self):
        v = val.bund(BUND_28, 10000, TODAY, date(2028, 8, 15), self.ctx, "s", BROKER_A)
        kinds = {e.kind: e for e in v.events}
        self.assertLess(kinds["accrued_paid"].amount, 0)
        settle = val.add_business_days(TODAY, 2)
        self.assertAlmostEqual(-kinds["accrued_paid"].amount, v.nominal * val.accrued_interest(1.0, BUND_28.maturity, settle) / 100, places=6)
        nominal = v.value_at_maturity
        self.assertAlmostEqual(kinds["gain"].amount, nominal - nominal * 96.5 * 1.001 / 100 - 1.0, places=2)

    def test_price_from_yield_matches_bundesbank_quotes(self):
        path = Path(__file__).resolve().parents[3] / "03_input" / "products" / "2026-10-28" / "bunds.csv"
        rows = list(csv.DictReader(path.open(encoding="utf-8")))
        settle = val.add_business_days(TODAY, 2)
        for r in rows:
            price = val.clean_price_from_yield(float(r["coupon_pa"]), date.fromisoformat(r["maturity_date"]), settle,
                                               float(r["yield_pa"]))
            self.assertAlmostEqual(price, float(r["price"]), delta=0.02, msg=r["product_name"])

    def test_curve_bootstrap_and_static_shift(self):
        curve = val.Curve(CURVE)
        self.assertAlmostEqual(curve.zero(1), 2.95, places=6)  # 1-year par = zero
        self.assertGreater(curve.zero(5), 3.17)  # upward sloping: zeros above par
        # Bought in two years, a bond maturing in 3.5 years has 1.5 years left: lower yield on this curve.
        self.assertLess(curve.shift(date(2030, 4, 28), TODAY, date(2028, 10, 28)), 0)
        later = date(2028, 2, 1)
        v = val.bund(BUND_28, 1000, later, BUND_28.maturity, self.ctx, "s", BROKER_FREE)
        self.assertAlmostEqual(v.yield_used, 3.1 + curve.shift(BUND_28.maturity, TODAY, later), places=9)

    def test_etf_final_year_cash_drag(self):
        no_drag = Quote(**{**ETF_28.__dict__, "duration": None, "wam": 10.0})
        with_drag = val.tm_etf(ETF_28, 10000, TODAY, ETF_28.maturity, self.ctx, "s", BROKER_FREE)
        full = val.tm_etf(no_drag, 10000, TODAY, ETF_28.maturity, self.ctx, "s", BROKER_FREE)
        self.assertLess(with_drag.value_at_maturity, full.value_at_maturity)  # €STR − TER < YTM − TER

    def test_accumulating_etf_vorabpauschale(self):
        v = val.tm_etf(ETF_28, 10000, TODAY, ETF_28.maturity, self.ctx, "s", BROKER_FREE)
        vap = [e for e in v.events if e.kind == "vorabpauschale"]
        self.assertEqual([e.date for e in vap], [date(2027, 1, 2), date(2028, 1, 2)])  # none in the redemption year
        gain = [e for e in v.events if e.kind == "gain"][0]
        self.assertAlmostEqual(gain.amount + sum(e.amount for e in vap), v.value_at_maturity - 10000, places=2)

    def test_guarantee_mode_counts_floating_interest_at_zero(self):
        g = val.Context(TODAY, val.Cash(0.03, "Hub", True), val.Curve(CURVE), 2.4, guarantee=True)
        self.assertEqual(val.call_money(CM, 900, TODAY, date(2027, 6, 1), g, "s").end_value, 900)


def replace_q(q, **changes):
    return Quote(**{**q.__dict__, **changes})


class NeutralityTests(TestCase):
    def test_engine_modules_never_import_ads_or_affiliate_code(self):
        root = Path(__file__).resolve().parent.parent
        for name in ("engine.py", "optimizer.py", "valuation.py", "tax.py"):
            tree = ast.parse((root / name).read_text())
            imported = {getattr(n, "module", None) or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
            imported |= {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
            for module in imported:
                self.assertFalse(module.startswith(("ads", "products", "django")), f"{name} imports {module}")
            self.assertNotIn("AffiliateLink", (root / name).read_text())
