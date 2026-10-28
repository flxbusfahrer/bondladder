from datetime import date
from decimal import Decimal as D

from django.test import SimpleTestCase

from planner import engine
from planner.engine import Budget, Cashflow, Goal, check_feasibility, funding_order

TODAY = date(2026, 11, 1)


def goal(name, amount, earliest=None, target=None, liquidity=engine.LOCKED, priority=2):
    return Goal(name, D(amount), earliest, target or earliest, liquidity, priority, id=name)


class FundingOrderTests(SimpleTestCase):
    def test_priority_then_undated_liquid_then_date(self):
        goals = [
            goal("late essential", 1, date(2029, 1, 1), priority=1),
            goal("nice soon", 1, date(2027, 1, 1), priority=3),
            goal("buffer", 1, liquidity=engine.LIQUID, priority=1),
            goal("early essential", 1, date(2027, 6, 1), priority=1),
        ]
        self.assertEqual([g.name for g in funding_order(goals)], ["buffer", "early essential", "late essential", "nice soon"])

    def test_liquidity_restricts_instruments_only(self):
        self.assertEqual(engine.ALLOWED_INSTRUMENTS[engine.LIQUID], {engine.CALL_MONEY, engine.MM_ETF})
        self.assertNotIn(engine.FIXED_DEPOSIT, engine.ALLOWED_INSTRUMENTS[engine.SEMI_LIQUID])


class FeasibilityTests(SimpleTestCase):
    def test_months_of_saving(self):
        self.assertEqual(engine.months_of_saving(TODAY, date(2027, 11, 1)), 12)
        self.assertEqual(engine.months_of_saving(TODAY, date(2026, 10, 1)), 0)

    def test_all_on_track(self):
        result = check_feasibility([goal("a", 1000, date(2027, 5, 1))], Budget(D(200), D(0)), [], TODAY)
        self.assertTrue(result.statuses[0].on_track)

    def test_essential_funded_fully_before_nice_to_have(self):
        goals = [goal("nice", 1000, date(2027, 1, 1), priority=3), goal("essential", 1000, date(2027, 6, 1), priority=1)]
        result = check_feasibility(goals, Budget(D(0), D(1500)), [], TODAY)
        by_name = {s.goal.name: s for s in result.statuses}
        self.assertEqual(by_name["essential"].funded, D(1000))
        self.assertEqual(by_name["nice"].shortfall, D(500))

    def test_later_goal_cannot_use_money_an_earlier_goal_needs(self):
        # 100/month. Early goal (priority 2) needs 600 by month 6. A later essential goal
        # gets processed first but must leave month-6 money for the early one.
        goals = [goal("early", 600, date(2027, 5, 1), priority=2), goal("late", 600, date(2027, 11, 1), priority=1)]
        result = check_feasibility(goals, Budget(D(100), D(0)), [], TODAY)
        by_name = {s.goal.name: s for s in result.statuses}
        self.assertTrue(by_name["late"].on_track)
        self.assertTrue(by_name["early"].on_track)

    def test_planned_payments(self):
        g = [goal("a", 1000, date(2027, 2, 1))]
        self.assertFalse(check_feasibility(g, Budget(D(100), D(0)), [], TODAY).statuses[0].on_track)
        bonus = [Cashflow(date(2026, 12, 15), D(800))]
        self.assertTrue(check_feasibility(g, Budget(D(100), D(0)), bonus, TODAY).statuses[0].on_track)
        holiday = [Cashflow(date(2026, 12, 1), D(-500))]
        result = check_feasibility([], Budget(D(100), D(0)), holiday, TODAY)
        self.assertEqual(result.uncovered_payments, holiday)

    def test_undated_liquid_goal_needs_money_now(self):
        result = check_feasibility([goal("buffer", 2000, liquidity=engine.LIQUID)], Budget(D(500), D(1000)), [], TODAY)
        self.assertEqual(result.statuses[0].shortfall, D(1000))
