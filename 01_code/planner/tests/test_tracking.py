"""Plan → do → track (planner.tracking): cash balance, check-ins, past payments, holdings, goals, undo."""
from datetime import date, timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from planner import ladder_service, optimizer, tracking, valuation as val
from planner.models import Budget, CashEvent, Goal, Holding, PlannedCashflow
from products import loader

D = Decimal


class TrackingTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        loader.load()

    def setUp(self):
        self.today = timezone.localdate()
        self.user = User.objects.create_user("tracker", password="pw-12345678")
        self.goal = Goal.objects.create(user=self.user, name="Master's", amount=D("8000"), liquidity="locked",
                                        priority=1, earliest_date=self.today + timedelta(days=700),
                                        target_date=self.today + timedelta(days=760))
        self.budget = Budget.objects.create(user=self.user, monthly_savings=D("300"), starting_capital=D("10000"))
        self.client.force_login(self.user)

    def past(self, days):
        return self.today - timedelta(days=days)


class CashAndPastPaymentsTests(TrackingTestCase):
    def test_past_planned_payments_are_not_counted_again(self):
        PlannedCashflow.objects.create(user=self.user, date=self.past(10), direction="in", amount=D("2000"),
                                       label="Bonus")
        PlannedCashflow.objects.create(user=self.user, date=self.past(5), direction="out", amount=D("500"),
                                       label="Holiday")
        _, budget, cashflows, _ = tracking.engine_inputs(self.user, self.today)
        self.assertEqual(cashflows, [])  # neither the bonus (again) nor money set aside for a payment already made
        self.assertEqual(budget.starting_capital, D("10000"))
        self.assertEqual(tracking.todo_count(self.user, self.today), 2)

    def test_confirmed_income_and_payment_move_the_balance_and_undo_restores(self):
        bonus = PlannedCashflow.objects.create(user=self.user, date=self.past(10), direction="in", amount=D("2000"),
                                               label="Bonus")
        trip = PlannedCashflow.objects.create(user=self.user, date=self.past(5), direction="out", amount=D("500"),
                                              label="Holiday")
        tracking.settle_cashflow(self.user, bonus, True, D("1800"), self.past(9))
        event = tracking.settle_cashflow(self.user, trip, True, D("650"), self.past(5))
        self.assertEqual(tracking.cash_balance(self.user), D("10000") + D("1800") - D("650"))
        tracking.undo(event)
        trip.refresh_from_db()
        self.assertEqual(trip.status, PlannedCashflow.Status.PLANNED)
        self.assertEqual(tracking.cash_balance(self.user), D("11800"))

    def test_payment_that_didnt_happen_leaves_cash_alone(self):
        trip = PlannedCashflow.objects.create(user=self.user, date=self.past(5), direction="out", amount=D("500"),
                                              label="Holiday")
        self.client.post(reverse("track:settle_payment", args=[trip.pk]), {"happened": "no"})
        trip.refresh_from_db()
        self.assertEqual(trip.status, PlannedCashflow.Status.SKIPPED)
        self.assertEqual(tracking.cash_balance(self.user), D("10000"))

    def test_future_payments_still_count(self):
        PlannedCashflow.objects.create(user=self.user, date=self.today + timedelta(days=30), direction="in",
                                       amount=D("1000"), label="Bonus")
        self.assertEqual(len(tracking.engine_inputs(self.user, self.today)[2]), 1)


class CheckInTests(TrackingTestCase):
    def test_saving_dates_since_the_cash_was_entered(self):
        Budget.objects.filter(pk=self.budget.pk).update(cash_set_at=timezone.now() - timedelta(days=75))
        budget = Budget.objects.get(pk=self.budget.pk)
        due = tracking.saving_dates_due(self.user, self.today, budget)
        self.assertEqual(len(due), 2)
        anchor = budget.cash_set_at.date()
        self.assertEqual(due, [val.add_months(anchor, 1), val.add_months(anchor, 2)])
        self.client.post(reverse("track:checkin"), {f"s-{due[0].isoformat()}": "300", f"s-{due[1].isoformat()}": "0"})
        self.assertEqual(tracking.saving_dates_due(self.user, self.today), [])
        self.assertEqual(tracking.cash_balance(self.user), D("10300"))

    def test_plan_saves_on_the_anchor_day(self):
        Budget.objects.filter(pk=self.budget.pk).update(cash_set_at=timezone.now() - timedelta(days=10))
        _, budget, _, _ = tracking.engine_inputs(self.user, self.today)
        dates = optimizer.saving_dates(self.today, self.today + timedelta(days=200), budget.savings_anchor)
        self.assertEqual(dates[0], val.add_months(budget.savings_anchor, 1))
        self.assertTrue(all(d > self.today for d in dates))

    def test_entering_the_cash_anew_resets_the_balance(self):
        tracking.confirm_saving(self.user, self.past(3), D("300"))
        self.assertEqual(tracking.cash_balance(self.user), D("10300"))
        data = {"budget-monthly_savings": "300", "budget-starting_capital": "9000"}
        self.client.post(reverse("planner:budget"), data)
        self.assertEqual(tracking.cash_balance(self.user), D("9000"))  # older confirmations are inside the new amount
        # Saving the budget without touching the amount keeps the tracked balance.
        tracking.confirm_saving(self.user, self.today, D("300"))
        self.client.post(reverse("planner:budget"), {"budget-monthly_savings": "350", "budget-starting_capital": "9300"})
        self.assertEqual(tracking.cash_balance(self.user), D("9300"))


class HoldingTests(TrackingTestCase):
    def holding(self, **kw):
        fields = dict(user=self.user, goal=self.goal, type="fixed_deposit", name="Festgeld 12M", issuer="Bank A",
                      account="Raisin", amount=D("4000"), rate_pa=D("3.0"), start=self.today,
                      maturity=self.today + timedelta(days=365), payout=D("4120"), tax_auto=False)
        fields.update(kw)
        return Holding(**fields)

    def test_purchase_takes_cash_and_the_plan_keeps_it_fixed(self):
        tracking.record_purchase(self.holding())
        self.assertEqual(tracking.cash_balance(self.user), D("6000"))
        ladder = ladder_service.build_for(self.user, use_cache=False)
        held = [r for r in ladder.rungs if r.held]
        self.assertEqual(len(held), 1)
        self.assertEqual((held[0].goal_key, held[0].quote.issuer), (f"g{self.goal.pk}", "Bank A"))
        self.assertNotIn("Raisin", ladder.accounts_new)  # the user has that account now
        self.assertTrue(held[0].firm)  # its terms are fixed
        # Its payout comes back long before the goal date and is re-invested or parked for the goal.
        self.assertIsNotNone(held[0].reinvested_into)

    def test_investment_made_is_marked_done_in_the_plan(self):
        tracking.record_purchase(self.holding())
        ladder = ladder_service.build_for(self.user, use_cache=False)
        plan = next(p for p in ladder.goals if p.goal.id == self.goal.pk)
        self.assertEqual(plan.held_count, 1)
        page = self.client.get(reverse("strategy:plan"))
        self.assertContains(page, "Investments made: 1")  # chip in the goal's header
        self.assertContains(page, 'class="done-mark"')  # ✓ in the table view
        self.assertContains(page, '"status": "held"')  # the flow chart draws a check on that bar

    def test_matured_holding_counts_as_cash_until_confirmed(self):
        h = self.holding(start=self.past(400), maturity=self.past(5))
        tracking.record_purchase(h)
        # The purchase event dates from now, so the cash is 6,000; the payout is expected on top.
        self.assertEqual(tracking.cash_available(self.user, self.today), D("6000") + D("4120"))
        self.assertEqual(tracking.engine_inputs(self.user, self.today)[3], [])  # not a fixed rung any more
        self.client.post(reverse("track:holding_payout", args=[h.pk]), {"amount": "4100", "date": self.past(3)})
        h.refresh_from_db()
        self.assertEqual(h.status, Holding.Status.CLOSED)
        self.assertEqual(tracking.cash_available(self.user, self.today), D("10100"))

    def test_undo_purchase_removes_the_holding(self):
        event = tracking.record_purchase(self.holding())
        tracking.undo(event)
        self.assertFalse(Holding.objects.exists())
        self.assertEqual(tracking.cash_balance(self.user), D("10000"))

    def test_i_did_this_is_prefilled_from_the_plan(self):
        ladder = ladder_service.build_for(self.user, use_cache=False)
        rung = next(r for r in ladder.rungs if r.firm and r.quote and r.quote.type in tracking.FIXED_TYPES)
        response = self.client.get(reverse("track:holding_new") + f"?rung={rung.key}")
        self.assertContains(response, "You bought it")
        self.assertContains(response, rung.quote.issuer)
        form = response.context["form"]
        data = {k: form.initial.get(k) for k in ("type", "name", "issuer", "account", "amount", "rate_pa", "maturity",
                                                  "payout")}
        data.update({"goal": self.goal.pk, "start": self.today, "tax_auto": "on", "rung": rung.key})
        response = self.client.post(reverse("track:holding_new"), {k: v for k, v in data.items() if v is not None})
        self.assertRedirects(response, reverse("track:month"))
        h = Holding.objects.get()
        self.assertEqual(h.product_id, rung.quote.id)
        self.assertAlmostEqual(float(tracking.cash_balance(self.user)), 10000 - rung.amount, delta=0.01)
        # The plan no longer proposes buying it again with the same money.
        again = ladder_service.build_for(self.user, use_cache=False)
        self.assertTrue(any(r.held for r in again.rungs))

    def test_payout_is_computed_if_left_empty(self):
        data = {"goal": self.goal.pk, "type": "fixed_deposit", "name": "FD", "issuer": "Bank B", "account": "Bank B",
                "amount": "1000", "rate_pa": "3", "start": self.today.isoformat(),
                "maturity": (self.today + timedelta(days=730)).isoformat(), "payout": "", "tax_auto": "on"}
        self.client.post(reverse("track:holding_new"), data)
        h = Holding.objects.get()
        self.assertAlmostEqual(float(h.payout), 1000 * 1.03 ** (730 / 365), places=1)


class GoalTests(TrackingTestCase):
    def test_due_goal_is_kept_liquid_then_confirmed(self):
        due = Goal.objects.create(user=self.user, name="Laptop", amount=D("1500"), liquidity="locked", priority=1,
                                  earliest_date=self.past(3), target_date=self.past(1))
        goals = {g.id: g for g in tracking.engine_inputs(self.user, self.today)[0]}
        self.assertEqual(goals[due.pk].earliest_date, self.today)  # due now, not skipped as "in the past"
        self.client.post(reverse("track:goal_done", args=[due.pk]), {"amount": "1400", "date": self.today})
        due.refresh_from_db()
        self.assertEqual(due.status, Goal.Status.DONE)
        self.assertEqual(tracking.cash_balance(self.user), D("8600"))
        self.assertNotIn(due.pk, {g.id for g in tracking.engine_inputs(self.user, self.today)[0]})
        tracking.undo(CashEvent.objects.get(kind=CashEvent.Kind.GOAL))
        due.refresh_from_db()
        self.assertEqual(due.status, Goal.Status.ACTIVE)


class PageTests(TrackingTestCase):
    def test_this_month_page_and_badge(self):
        PlannedCashflow.objects.create(user=self.user, date=self.past(10), direction="in", amount=D("2000"),
                                       label="Bonus")
        response = self.client.get(reverse("track:month"))
        self.assertContains(response, "Track goals")
        self.assertContains(response, "Did “Bonus” arrive?")
        self.assertContains(response, 'class="nav-badge"')
        self.assertContains(response, "To do now")
        self.assertContains(response, "Your investments")

    def test_plan_page_offers_i_did_this(self):
        response = self.client.get(reverse("strategy:plan"))
        self.assertContains(response, "I did this")


class RenameTests(TrackingTestCase):
    def test_track_goals_page_and_old_address(self):
        self.assertEqual(reverse("track:month"), "/track/")
        self.assertContains(self.client.get("/track/"), "Track goals")
        self.assertRedirects(self.client.get("/this-month/"), "/track/")


class TestToolsTests(TrackingTestCase):
    def test_simulated_date_makes_check_ins_due_and_can_be_ended(self):
        later = self.today + timedelta(days=70)
        self.client.post(reverse("track:set_date"), {"date": later.isoformat(), "next": "/track/"})
        response = self.client.get(reverse("track:month"))
        self.assertContains(response, "Simulated date")
        self.assertContains(response, "Did you put your savings aside?")  # two saving dates have passed by then
        self.assertEqual(len(response.context["saving_dates"]), 2)
        # A check-in on the simulated date counts in the simulated present.
        dates = response.context["saving_dates"]
        self.client.post(reverse("track:checkin"), {f"s-{d.isoformat()}": "300" for d in dates})
        self.assertNotContains(self.client.get(reverse("track:month")), "Did you put your savings aside?")
        self.client.post(reverse("track:set_date"), {"action": "today", "next": "/track/"})
        self.assertNotContains(self.client.get(reverse("track:month")), "Simulated date")

    def test_reset_deletes_progress_but_keeps_goals_and_budget(self):
        trip = PlannedCashflow.objects.create(user=self.user, date=self.past(5), direction="out", amount=D("500"),
                                              label="Holiday")
        tracking.settle_cashflow(self.user, trip, True, D("500"), self.past(5))
        tracking.record_purchase(Holding(user=self.user, goal=self.goal, type="fixed_deposit", name="FD", issuer="B",
                                         account="B", amount=D("1000"), rate_pa=D("3"), start=self.today,
                                         maturity=self.today + timedelta(days=365), payout=D("1030")))
        self.client.post(reverse("track:reset_account"))
        self.assertFalse(CashEvent.objects.filter(user=self.user).exists())
        self.assertFalse(Holding.objects.filter(user=self.user).exists())
        trip.refresh_from_db()
        self.assertEqual(trip.status, PlannedCashflow.Status.PLANNED)
        self.assertTrue(Goal.objects.filter(pk=self.goal.pk).exists())
        self.assertEqual(tracking.cash_balance(self.user), D("10000"))

    def test_account_menu_offers_the_tools(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, "Set date")
        self.assertContains(response, "Reset this account")
