import ast
import csv
import math
from dataclasses import replace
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


class UniverseTests(TestCase):
    """The user's investment universe (plan §4)."""
    g = goal(amount=10000, earliest=date(2029, 6, 1))

    def test_excluded_country_is_never_chosen(self):
        self.assertIn("fd12", ids(run([self.g], market(CM, FD12), Preferences(hurdle=0))))
        found = ids(run([self.g], market(CM, FD12), Preferences(hurdle=0, excluded_countries=("NL",))))
        self.assertNotIn("fd12", found)
        self.assertIn("cm", found)

    def test_tax_auto_only_drops_deposits_without_withholding(self):
        found = ids(run([self.g], market(*ALL), Preferences(hurdle=0, tax_auto_only=True)))
        self.assertNotIn("fd12", found)  # tax_auto="no"
        self.assertTrue(found)

    def test_excluded_types_are_never_chosen(self):
        prefs = Preferences(hurdle=0, excluded_asset_types=(FIXED_DEPOSIT, TM_ETF))
        for rung in run([self.g], market(*ALL), prefs).rungs:
            self.assertNotIn(rung.option.type, (FIXED_DEPOSIT, TM_ETF))

    def test_call_money_cannot_be_excluded(self):
        prefs = Preferences(hurdle=0, excluded_asset_types=(CALL_MONEY, FIXED_DEPOSIT, BUND, TM_ETF, MM_ETF))
        types = {r.option.type for r in run([self.g], market(*ALL), prefs).rungs}
        self.assertEqual(types, {CALL_MONEY})

    def test_payment_reserve_works_without_call_money(self):
        # Every call-money offer filtered out: the payment is still covered (current account at 0 %).
        payment = engine.Cashflow(date(2027, 6, 1), D(-2000), "Deposit")
        ladder = run([], market(CM, FD12, brokers=()), Preferences(excluded_countries=("DE", "NL")),
                     capital=5000, cashflows=[payment])
        self.assertTrue(ladder.reserves[0].on_track)


class ParkingTests(TestCase):
    """A payout that comes back 30–90 days before the goal gets its own call-money rung (plan §3)."""
    # FD12 bought today matures 28 Oct 2027 and is released 2 business days later (1 Nov 2027).

    def plan(self, earliest, **kw):
        return run([goal(amount=10000, earliest=earliest)], market(CM, FD12), Preferences(hurdle=0),
                   capital=10000, **kw).goals[0]

    def test_short_gap_gets_a_visible_call_money_rung(self):
        plan = self.plan(date(2027, 12, 27))  # 56 days after the release
        parent = next(r for r in plan.rungs if r.reinvested_into)
        child = next(r for r in plan.rungs if r.key == parent.reinvested_into)
        self.assertTrue(parent.parked_after)
        self.assertEqual(parent.quote.id, "fd12")
        self.assertEqual(child.quote.id, "cm")  # the parking account the valuation assumes (best call money)
        self.assertEqual(child.start, date(2027, 11, 1))
        self.assertEqual(child.end, plan.due)

    def test_parking_rung_keeps_the_value_and_locked_amount(self):
        from planner import optimizer

        visible = self.plan(date(2027, 12, 27))
        old = optimizer.VISIBLE_PARKING_MIN_DAYS
        optimizer.VISIBLE_PARKING_MIN_DAYS = 10 ** 6  # the old behaviour: parked implicitly
        try:
            implicit = self.plan(date(2027, 12, 27))
        finally:
            optimizer.VISIBLE_PARKING_MIN_DAYS = old
        self.assertFalse(any(r.reinvested_into for r in implicit.rungs))
        self.assertAlmostEqual(visible.value, implicit.value, delta=1.0)
        self.assertAlmostEqual(visible.locked, implicit.locked, delta=1.0)
        self.assertGreater(visible.locked, 0)

    def test_gap_under_30_days_stays_implicit(self):
        plan = self.plan(date(2027, 11, 20))  # 19 days after the release
        self.assertFalse(any(r.reinvested_into for r in plan.rungs))

    def test_calendar_says_park(self):
        ladder = run([goal(amount=10000, earliest=date(2027, 12, 27))], market(CM, FD12), Preferences(hurdle=0),
                     capital=10000)
        self.assertTrue(any(i.label.startswith("Park in call money") for i in ladder.calendar))


class AlternativesTests(TestCase):
    def test_alternatives_are_distinct_and_explained(self):
        plan = run([goal(amount=10000, earliest=date(2029, 6, 1))], market(*ALL)).goals[0]
        for rung in plan.rungs:
            self.assertLessEqual(len(rung.alternatives), 5)
        rung = plan.rungs[0]
        self.assertEqual(len({a.label for a in rung.alternatives}), len(rung.alternatives))
        for a in rung.alternatives:
            self.assertNotEqual(a.provider, "Current account")
            if a.difference > 0.005:
                self.assertTrue("hurdle" in a.reason or "limit" in a.reason or "equal" in a.reason, a.reason)

    def test_at_most_five_and_one_slot_for_another_type(self):
        # Seven near-identical 24-month deposits would fill all five slots; the last one goes to another type.
        deposits = [Quote(**{**FD24.__dict__, "id": f"fd24-{i}", "issuer": f"Bank {i}", "yield_pa": 3.7 - i * 0.01})
                    for i in range(7)]
        plan = run([goal(amount=10000, earliest=date(2029, 6, 1))], market(CM, BUND_28, *deposits),
                   Preferences(hurdle=0)).goals[0]
        alts = plan.rungs[0].alternatives
        self.assertEqual(len(alts), 5)
        self.assertEqual(plan.rungs[0].option.type, FIXED_DEPOSIT)
        self.assertEqual(sum(a.type == "Fixed deposit" for a in alts), 4)
        self.assertTrue(alts[-1].best_of_type)
        self.assertNotEqual(alts[-1].type, "Fixed deposit")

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
        from planner import curves

        zeros = dict(curves.bootstrap_par(CURVE))
        self.assertAlmostEqual(curves.to_annual(zeros[1.0]), 2.95, places=6)  # 1-year par = zero
        self.assertGreater(curves.to_annual(zeros[5.0]), 3.17)  # upward sloping: zeros above par
        curve = val.Curve(CURVE)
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


class CurveTests(TestCase):
    """planner.curves: bootstrap, Nelson-Siegel, forward identity (plan §5.3, §5.7)."""
    BBK = ((1, 2.95), (2, 3.08), (3, 3.12), (4, 3.14), (5, 3.17), (6, 3.22), (7, 3.26), (8, 3.31), (9, 3.36),
           (10, 3.40))

    def test_bootstrap_reprices_the_par_bonds(self):
        from planner import curves

        zeros = dict(curves.bootstrap_par(self.BBK))
        for n, par in self.BBK:
            dfs = [math.exp(-zeros[float(k)] * k) for k in range(1, n + 1)]
            self.assertAlmostEqual(par / 100 * sum(dfs) + dfs[-1], 1.0, places=12)

    def test_forward_identity_and_flat_curve(self):
        from planner import curves

        ns = curves.fit_curve(self.BBK, short_rate=2.44)
        for a, b in ((0.5, 1.0), (1.0, 1.0), (2.0, 3.0)):
            self.assertAlmostEqual(ns.zero(a + b) * (a + b), ns.zero(a) * a + ns.forward(a, a + b) * b, places=12)
        flat = curves.fit_curve([(t, 3.0) for t in range(1, 6)])
        for a in (0.5, 1, 3):
            self.assertAlmostEqual(flat.forward(a, a + 1), flat.zero(1), places=6)

    def test_fit_quality_on_bundesbank_data(self):
        from planner import curves

        ns = curves.fit_curve(self.BBK, short_rate=2.44)
        print(f"\n  Nelson-Siegel fit to Bundesbank 28 Oct 2026: RMSE {ns.rmse_bp:.1f} bp (zero rates incl. €STR), "
              f"max par residual {max(abs(ns.par_yield(n) - y) for n, y in self.BBK) * 100:.1f} bp")
        self.assertLess(ns.rmse_bp, 10.0)  # the page warns above 10 bp


class RateAssumptionTests(TestCase):
    """Constant curve vs market-implied forwards (plan §5.1, §5.2, §5.7)."""

    def setUp(self):
        from planner import curves

        self.curves = curves
        self.official = curves.fit_curve(CURVE, short_rate=2.4)

    def ctx(self, mode="constant", user=None):
        model = self.curves.RateModel(self.official, user, mode, TODAY)
        return val.Context(TODAY, val.Cash(0.03, "Hub", True, model), model, 2.4)

    def deposit(self, term, rate):
        return Quote(f"fd{term}", FIXED_DEPOSIT, "FD", "Bank", country="DE", rating="AAA", insured=True,
                     insurance_limit=100000, yield_pa=rate, term_months=term, accumulating=True, payouts_per_year=1)

    def test_no_arbitrage_two_years_equal_one_plus_one_forward(self):
        # Deposits with zero spread over the curve: "2 years now" = "1 year now + 1 year at the forward rate".
        z = lambda years: self.curves.to_annual(self.official.zero(years))
        ctx = self.ctx("forward")
        fd1, fd2 = self.deposit(12, z(1)), self.deposit(24, z(2))
        two = val.fixed_deposit(fd2, 1000, TODAY, date(2028, 10, 28), ctx, "s").value_at_maturity
        first = val.fixed_deposit(fd1, 1000, TODAY, date(2027, 10, 28), ctx, "s")
        second = val.fixed_deposit(fd1, first.value_at_maturity, first.maturity, date(2028, 10, 28), ctx, "s")
        self.assertAlmostEqual(second.value_at_maturity, two, delta=0.01)  # 366-day year: < 1 cent per €1,000
        # Under "constant" the same roll earns less on this rising curve (the forward is above today's 1y rate).
        const = val.fixed_deposit(fd1, first.value_at_maturity, first.maturity, date(2028, 10, 28), self.ctx(), "s")
        self.assertLess(const.value_at_maturity, second.value_at_maturity)

    def test_deposit_shift_in_constant_mode_and_with_a_user_curve(self):
        later = date(2027, 10, 28)
        self.assertEqual(self.ctx().curve.deposit_shift(later, 1.0), 0.0)
        higher = self.curves.fit_curve([(t, y + 0.5) for t, y in CURVE], short_rate=2.9)
        shift = self.ctx(user=higher).curve.deposit_shift(later, 1.0)
        self.assertAlmostEqual(shift, 0.5, delta=0.03)  # a curve 50 bp higher: future rates ~50 bp higher
        # Today's offers keep their quoted rates whatever the curve.
        self.assertEqual(val.deposit_rate_at(FD12, TODAY, self.ctx(user=higher)), FD12.yield_pa)

    def test_floating_rate_follows_the_forwards_and_is_floored(self):
        a = val.call_money(CM, 10000, TODAY, date(2029, 10, 28), self.ctx(), "s")
        b = val.call_money(CM, 10000, TODAY, date(2029, 10, 28), self.ctx("forward"), "s")
        self.assertGreater(b.end_value, a.end_value)  # rising curve: call-money rates rise
        crash = self.curves.fit_curve([(t, -4.0) for t, _ in CURVE], short_rate=-4.0)
        floored = val.call_money(CM, 10000, TODAY, date(2029, 10, 28), self.ctx(user=crash), "s")
        self.assertGreaterEqual(floored.end_value, 10000 - 1e-6)  # retail rate floored at 0 %

    def test_payment_reserves_stay_at_zero(self):
        model = self.curves.RateModel(self.official, None, "forward", TODAY)
        g = val.Context(TODAY, val.Cash(0.03, "Hub", True, model), model, 2.4, guarantee=True)
        self.assertAlmostEqual(val.call_money(CM, 1000, TODAY, date(2028, 1, 1), g, "s").end_value, 1000)

    def test_bund_carry_forward_on_a_flat_curve_keeps_the_yield(self):
        flat = self.curves.fit_curve([(t, 3.1) for t in range(1, 6)], short_rate=3.1 * 360 / 365)
        model = self.curves.RateModel(flat, None, "forward", TODAY)
        ctx = val.Context(TODAY, val.Cash(0.03, "Hub", True, model), model, 2.4)
        later = date(2027, 10, 28)
        spot = val.clean_price_from_yield(BUND_28.coupon_pa, BUND_28.maturity, val.add_business_days(TODAY, 2), 3.1)
        bund = Quote(**{**BUND_28.__dict__, "price": spot})  # priced exactly at 3.1 %
        self.assertAlmostEqual(val.bund_yield_at(bund, later, ctx), 3.1, delta=0.03)

    def test_bund_forward_tracks_the_curve_forward(self):
        later = date(2027, 10, 28)
        ctx = self.ctx("forward")
        fwd = val.bund_yield_at(BUND_28, later, ctx)
        rule = BUND_28.yield_pa + ctx.curve.shift(BUND_28.maturity, TODAY, later)  # f(s, M) − z(M): generic shift
        self.assertAlmostEqual(fwd, rule, delta=0.15)  # coupon effects only
        self.assertNotEqual(fwd, val.bund_yield_at(BUND_28, later, self.ctx()))

    def test_firm_fixed_rates_are_the_same_in_both_modes(self):
        g = goal(amount=10000, earliest=date(2029, 6, 1))
        a = run([g], market(*ALL), Preferences(hurdle=0))
        b = run([g], market(*ALL), Preferences(hurdle=0, rate_assumption="forward"))
        firm = lambda l: {r.quote.id: round(r.option.valuation.yield_used, 6) for r in l.rungs
                          if r.firm and r.quote and r.quote.type in (FIXED_DEPOSIT, BUND)}
        # Bought today = today's quote in both modes. (Which product is bought today may differ: the two-stage
        # valuation counts the re-investment of an early payout at the rates each assumption expects.)
        for ladder in (a, b):
            for r in ladder.rungs:
                if r.firm and r.quote and r.quote.type == FIXED_DEPOSIT:
                    self.assertEqual(r.option.valuation.yield_used, r.quote.yield_pa)
        for k in firm(a).keys() & firm(b).keys():
            self.assertEqual(firm(a)[k], firm(b)[k])
        # Floating parts (parked payouts, call money) differ: goals are sized to the target, so the money needed does.
        needed = lambda l: sum(r.amount for r in l.rungs if r.tranche.kind != "reinvest")
        self.assertNotAlmostEqual(needed(a), needed(b), places=0)

    def test_risk_measures_from_the_purchase_date(self):
        ctx = self.ctx("forward")
        start, sale = date(2027, 4, 28), date(2027, 10, 28)
        self.assertEqual(ctx.curve.shift(BUND_28.maturity, start, start), 0.0)
        expected = ctx.curve._rate_at(sale, BUND_28.maturity) - ctx.curve._rate_at(start, BUND_28.maturity)
        self.assertAlmostEqual(ctx.curve.shift(BUND_28.maturity, start, sale), expected, places=12)


class CalendarSourceTests(TestCase):
    def test_every_investment_names_its_source(self):
        bonus = engine.Cashflow(date(2027, 3, 1), D(2000), "Bonus", certain=True)
        ladder = run([goal(amount=12000, earliest=date(2029, 6, 1))], market(CM, FD12, FD24), Preferences(hurdle=0),
                     capital=3000, monthly=300, cashflows=[bonus])
        buys = [i for i in ladder.calendar if i.kind == "buy"]
        self.assertTrue(buys)
        self.assertTrue(all(i.source for i in buys))
        sources = {i.source for i in buys}
        self.assertIn("Money available now", sources)
        self.assertIn("One-time payment: Bonus", sources)
        self.assertTrue(any(s.startswith("Monthly savings ") and "20" in s for s in sources))  # names the months
        self.assertTrue(all(i.source for i in ladder.calendar if i.kind in ("payout", "goal")))


class SwapCurveTests(TestCase):
    """Floating rates follow the €STR swap (OIS) curve if one is loaded (plan §5, sample values)."""
    OIS = ((0.0833, 2.45), (0.25, 2.59), (0.5, 2.73), (1, 2.94), (2, 3.05), (3, 3.07), (4, 3.07), (5, 3.07), (7, 3.09),
           (8, 3.11), (10, 3.16))

    def model(self, mode, with_ois=True):
        from planner import curves

        m = Market((), (), TODAY, 2.4, "demo", CURVE, float_curve=self.OIS if with_ois else ())
        from planner.optimizer import rate_model
        return rate_model(m, Preferences(rate_assumption=mode), TODAY)

    def test_money_market_points_convert_exactly(self):
        from planner import curves

        cc = curves.money_market_to_cc(2.59, 0.25)
        self.assertAlmostEqual(math.exp(cc * 0.25), 1 + 0.0259 * 0.25 * 365 / 360, places=12)

    def test_forward_mode_uses_the_swap_curve_for_floating_rates(self):
        with_ois, without = self.model("forward"), self.model("forward", with_ois=False)
        start, end = date(2028, 10, 28), date(2030, 10, 28)
        g1 = with_ois.growth(math.log(1.03), start, end)
        g2 = without.growth(math.log(1.03), start, end)
        self.assertNotAlmostEqual(g1, g2, places=4)  # the swap curve, not the Bund curve, drives call money
        # Fixed products still price off the Bund curve.
        self.assertEqual(with_ois.shift(date(2030, 8, 15), TODAY, start), without.shift(date(2030, 8, 15), TODAY, start))

    def test_constant_mode_is_unaffected(self):
        g = self.model("constant").growth(math.log(1.03), date(2027, 1, 1), date(2029, 1, 1))
        self.assertAlmostEqual(g, 1.03 ** (731 / 365), places=9)  # 2028 is a leap year


class CallMoneyGuaranteeTests(TestCase):
    """Offer rates hold for their rate guarantee, then the typical market rate (median of the offers)."""
    TOP = Quote("top", CALL_MONEY, "Neugeld", "Top Bank", country="DE", rating="AAA", insured=True, yield_pa=3.05,
                payouts_per_year=1, tax_auto="yes", target_customer="new_money")
    LOW = Quote("low", CALL_MONEY, "Tagesgeld", "Low Bank", country="DE", rating="AAA", insured=True, yield_pa=1.5,
                payouts_per_year=1, tax_auto="yes")
    MID = Quote("mid", CALL_MONEY, "Tagesgeld", "Mid Bank", country="DE", rating="AAA", insured=True, yield_pa=1.8,
                payouts_per_year=1, tax_auto="yes")

    def ctx(self):
        return val.Context(TODAY, val.Cash(0.0, "x", True), val.Curve(()), 2.4, call_money_market=1.8)

    def test_offer_rate_then_market_rate(self):
        end = date(2028, 10, 28)
        v = val.call_money(self.TOP, 10000, TODAY, end, self.ctx(), "s")
        step = val.add_months(TODAY, 6)
        expected = 10000 * 1.0305 ** ((step - TODAY).days / 365) * 1.018 ** ((end - step).days / 365)
        self.assertAlmostEqual(v.end_value, expected, places=2)
        self.assertTrue(v.notes and "typical call-money rate" in v.notes[0])

    def test_below_market_offers_keep_their_rate_and_parking_has_no_guarantee(self):
        end = date(2028, 10, 28)
        low = val.call_money(self.LOW, 10000, TODAY, end, self.ctx(), "s")
        self.assertAlmostEqual(low.end_value, 10000 * 1.015 ** ((end - TODAY).days / 365), places=2)
        parked = val.call_money(self.TOP, 10000, TODAY, end, self.ctx(), "s", guarantee_months=0)
        self.assertAlmostEqual(parked.end_value, 10000 * 1.018 ** ((end - TODAY).days / 365), places=2)

    def test_top_call_money_no_longer_beats_fixed_deposits_for_years(self):
        # The case of the Fiat goal: a 3.05 % new-money offer vs fixed deposits for a goal four years out.
        fd = Quote("fd36", FIXED_DEPOSIT, "Festgeld 36M", "German Bank", country="DE", rating="AAA", insured=True,
                   insurance_limit=100000, yield_pa=2.9, term_months=36, tax_auto="yes")
        for mode in ("constant", "forward"):
            ladder = run([goal(amount=8000, earliest=date(2030, 12, 1))], market(self.TOP, self.LOW, self.MID, fd,
                         brokers=()), Preferences(hurdle=0, rate_assumption=mode), capital=8000)
            first = ladder.goals[0].rungs[0]
            self.assertEqual(first.quote.id, "fd36", mode)


class CallMoneyBonusTests(TestCase):
    """Bonus rates count until they end (date in the data, else months from today), then the base rate."""
    DATED = Quote("tr", CALL_MONEY, "Verrechnungskonto", "Promo Broker", country="DE", rating="AAA", insured=True,
                  yield_pa=2.5, payouts_per_year=1, tax_auto="yes", promo_yield_pa=5.0, promo_until=date(2027, 2, 1),
                  target_customer="new")
    MONTHS = Quote("ing", CALL_MONEY, "Extra-Konto", "Promo Bank", country="DE", rating="AAA", insured=True,
                   yield_pa=0.75, payouts_per_year=1, tax_auto="yes", promo_yield_pa=3.75, promo_months=4,
                   target_customer="new")

    def ctx(self, market=2.6):
        return val.Context(TODAY, val.Cash(0.0, "x", True), val.Curve(()), 2.4, call_money_market=market)

    @staticmethod
    def grow(rate, start, end):
        return (1 + rate / 100) ** ((end - start).days / 365)

    def test_dated_bonus_then_base_rate(self):
        end, bonus_end = date(2028, 10, 28), date(2027, 2, 1)
        v = val.call_money(self.DATED, 10000, TODAY, end, self.ctx(), "s")
        expected = 10000 * self.grow(5.0, TODAY, bonus_end) * self.grow(2.5, bonus_end, end)
        self.assertAlmostEqual(v.end_value, expected, places=2)
        self.assertEqual(v.bonus_until, bonus_end)
        self.assertIn("Bonus rate 5.00 % until 01 Feb 2027, then the base rate 2.50 %", v.notes[0])

    def test_after_the_bonus_never_more_than_the_typical_rate(self):
        end, bonus_end = date(2028, 10, 28), date(2027, 2, 1)
        v = val.call_money(self.DATED, 10000, TODAY, end, self.ctx(market=1.8), "s")
        expected = 10000 * self.grow(5.0, TODAY, bonus_end) * self.grow(1.8, bonus_end, end)
        self.assertAlmostEqual(v.end_value, expected, places=2)
        self.assertIn("typical call-money rate", v.notes[0])

    def test_bonus_months_count_from_today_not_from_a_later_start(self):
        start, end = date(2026, 12, 28), date(2027, 12, 28)
        bonus_end = val.add_months(TODAY, 4)
        v = val.call_money(self.MONTHS, 10000, start, end, self.ctx(), "s")
        expected = 10000 * self.grow(3.75, start, bonus_end) * self.grow(0.75, bonus_end, end)
        self.assertAlmostEqual(v.end_value, expected, places=2)
        self.assertEqual(v.bonus_until, bonus_end)

    def test_no_bonus_after_it_ended_or_at_an_existing_account(self):
        end = date(2028, 10, 28)
        late = val.call_money(self.DATED, 10000, date(2027, 3, 1), end, self.ctx(), "s")
        self.assertIsNone(late.bonus_until)
        self.assertAlmostEqual(late.end_value, 10000 * self.grow(2.5, date(2027, 3, 1), end), places=2)
        for kw in (dict(bonus=False), dict(guarantee_months=0)):
            v = val.call_money(self.DATED, 10000, TODAY, end, self.ctx(), "s", **kw)
            self.assertIsNone(v.bonus_until, kw)
            self.assertAlmostEqual(v.end_value, 10000 * self.grow(2.5, TODAY, end), places=2)

    def test_new_customer_bonus_skipped_when_the_user_has_the_account(self):
        m = market(self.DATED, brokers=())
        g = [goal(amount=5000, earliest=date(2027, 6, 1), liquidity=LIQUID)]
        new = run(g, m, Preferences(hurdle=0), capital=5000)
        held = run(g, m, Preferences(hurdle=0, my_brokers=("Promo Broker",)), capital=5000)
        rung = next(r for r in new.goals[0].rungs if r.quote and r.quote.id == "tr")
        self.assertEqual(rung.option.valuation.bonus_until, date(2027, 2, 1))
        self.assertTrue(any("Bonus rate 5.00 % until 01 Feb 2027 included" in str(b[1]) for b in rung.badges))
        rung = next(r for r in held.goals[0].rungs if r.quote and r.quote.id == "tr")
        self.assertIsNone(rung.option.valuation.bonus_until)
        self.assertTrue(any("not included" in str(b[1]) for b in rung.badges))


class WarningTests(TestCase):
    def test_verified_broker_cash_is_not_flagged_as_sample(self):
        flagged = BrokerQuote("B", cash_rate=2.0, sample_fields=("cash_rate_pct",))
        self.assertTrue(flagged.cash_quote().sample)
        self.assertFalse(replace(flagged, verified=True).cash_quote().sample)

    def test_no_warning_for_rates_older_than_a_week(self):
        ladder = build_ladder([goal()], engine.Budget(D(0), D(10000)), [], market(*ALL), Preferences(),
                              tax.TaxProfile(), TODAY + timedelta(days=30))
        self.assertFalse([w for w in ladder.warnings if "days old" in str(w)])


class AccountSetTests(TestCase):
    """New accounts are decided for the whole plan, not by whichever goal is decided first."""

    def greedy(self, goals, m, prefs, **kw):
        from planner import optimizer
        budget = engine.Budget(D(kw.get("monthly", 0)), D(kw.get("capital", 20000)))
        plans, planner, free = optimizer._simulate(goals, budget, list(kw.get("cashflows", ())), m, prefs,
                                                   tax.TaxProfile(), TODAY, {}, fast=True)
        optimizer._finish(plans, planner, free, m, prefs, tax.TaxProfile(), TODAY, fast=True)
        return optimizer.plan_net(plans, free) - prefs.hurdle * len(optimizer.used_accounts(plans, prefs))

    def final(self, goals, m, prefs, **kw):
        from planner import optimizer
        ladder = run(goals, m, prefs, monthly=kw.get("monthly", 0), capital=kw.get("capital", 20000),
                     cashflows=kw.get("cashflows", ()))
        plans = ladder.goals + ladder.reserves
        return optimizer.plan_net(plans, ladder.free) - prefs.hurdle * len(ladder.accounts_new), ladder

    def test_never_worse_than_the_greedy_order(self):
        cases = [
            ([goal(liquidity=LIQUID, earliest=None, amount=2000, gid=1), goal("Car", 8000, date(2029, 6, 1),
                                                                             SEMI_LIQUID, 2, gid=2)], {}),
            ([goal("Trip", 900, date(2027, 6, 1), gid=1), goal("Flat", 15000, date(2029, 9, 1), gid=2)], {"monthly": 400}),
            ([goal(liquidity=LIQUID, earliest=None, amount=3000, gid=1), goal("MSc", 9000, date(2028, 9, 1), gid=2)],
             {"monthly": 300, "capital": 5000}),
        ]
        for goals, kw in cases:
            for prefs in (Preferences(), Preferences(hurdle=60)):
                score, ladder = self.final(goals, market(*ALL), prefs, **kw)
                self.assertGreaterEqual(score, self.greedy(goals, market(*ALL), prefs, **kw) - 1.0)

    def test_accounts_used_are_reported_and_respect_the_cap(self):
        g = [goal(liquidity=LIQUID, earliest=None, amount=2000, gid=1), goal("Car", 8000, date(2029, 6, 1), gid=2)]
        ladder = run(g, market(*ALL), Preferences(max_accounts=1))
        self.assertLessEqual(len(ladder.accounts_new), 1)
        used = {r.option.account for r in ladder.rungs if r.quote is not None}
        self.assertTrue(set(ladder.accounts_new) <= used)
