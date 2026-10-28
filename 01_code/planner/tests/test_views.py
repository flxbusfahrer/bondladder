from datetime import timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from planner.models import Budget, Goal, GoalBrief, PlannedCashflow


def make_goal(user, **kwargs):
    fields = dict(name="Master", amount=Decimal("8000"), target_date=timezone.localdate() + timedelta(days=700))
    fields.update(kwargs)
    return Goal.objects.create(user=user, **fields)


class GoalModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("u", password="x")
        self.today = timezone.localdate()

    def build(self, **kwargs):
        fields = dict(user=self.user, name="g", amount=Decimal("100"), liquidity=Goal.Liquidity.LOCKED)
        fields.update(kwargs)
        return Goal(**fields)

    def test_date_required_unless_liquid(self):
        with self.assertRaises(ValidationError):
            self.build().full_clean()
        self.build(liquidity=Goal.Liquidity.LIQUID).full_clean()

    def test_earliest_defaults_to_target_and_must_not_be_after_it(self):
        goal = self.build(target_date=self.today + timedelta(days=30))
        goal.full_clean()
        self.assertEqual(goal.earliest_date, goal.target_date)
        with self.assertRaises(ValidationError):
            self.build(target_date=self.today + timedelta(days=30), earliest_date=self.today + timedelta(days=60)).full_clean()

    def test_past_dates_rejected_near_term_allowed(self):
        with self.assertRaises(ValidationError):
            self.build(target_date=self.today - timedelta(days=1)).full_clean()
        self.build(target_date=self.today).full_clean()

    def test_far_goal_warns(self):
        self.assertTrue(self.build(target_date=self.today + timedelta(days=365 * 11)).warnings())


class OnboardingTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("u", password="x")
        self.client.force_login(self.user)

    def test_start_routes_by_progress(self):
        self.assertRedirects(self.client.get(reverse("planner:start")), reverse("planner:goals"))
        make_goal(self.user)
        self.assertRedirects(self.client.get(reverse("planner:start")), reverse("planner:budget"))
        Budget.objects.create(user=self.user, monthly_savings=Decimal("200"))
        self.assertRedirects(self.client.get(reverse("planner:start")), reverse("planner:overview"))

    def test_signup_leads_to_goal_planning(self):
        self.client.logout()
        response = self.client.post(reverse("signup"), {
            "username": "newbie", "email": "", "password1": "a-Long-pass-123", "password2": "a-Long-pass-123",
        }, follow=True)
        self.assertEqual(response.redirect_chain[-1][0], reverse("planner:goals"))

    def test_add_goal_via_form(self):
        target = timezone.localdate() + timedelta(days=400)
        self.client.post(reverse("planner:goals"), {
            "goal-name": "Car", "goal-amount": "6000", "goal-target_date": target.isoformat(),
            "goal-liquidity": "semi_liquid", "goal-priority": "3",
        })
        goal = Goal.objects.get(user=self.user)
        self.assertEqual((goal.name, goal.earliest_date, goal.priority), ("Car", target, 3))

    def test_brief_is_saved_and_shown_next_to_manual_form(self):
        self.client.post(reverse("planner:brief_save"), {"text": "Master in 2028, about 8k"})
        self.assertEqual(GoalBrief.objects.get(user=self.user).text, "Master in 2028, about 8k")
        self.assertContains(self.client.get(reverse("planner:goals") + "?tab=manual"), "Master in 2028, about 8k")

    def test_budget_and_payments(self):
        make_goal(self.user)
        self.client.post(reverse("planner:budget"), {"budget-monthly_savings": "400", "budget-starting_capital": "1000"})
        self.assertEqual(Budget.objects.get(user=self.user).monthly_savings, Decimal("400"))
        self.client.post(reverse("planner:cashflow_add"), {
            "cf-label": "Bonus", "cf-direction": "in", "cf-amount": "500",
            "cf-date": (timezone.localdate() + timedelta(days=50)).isoformat(),
        })
        self.assertEqual(PlannedCashflow.objects.get(user=self.user).signed_amount, Decimal("500"))
        self.assertContains(self.client.get(reverse("planner:overview")), "On track")


class ScopingTests(TestCase):
    """Other users' goals, briefs and payments are invisible (404) and untouchable."""

    def test_cannot_touch_other_users_objects(self):
        owner = User.objects.create_user("owner", password="x")
        goal = make_goal(owner)
        payment = PlannedCashflow.objects.create(user=owner, date=timezone.localdate() + timedelta(days=5),
                                                 direction="out", amount=Decimal("10"), label="x")
        GoalBrief.objects.create(user=owner, text="secret plans")
        self.client.force_login(User.objects.create_user("intruder", password="x"))
        self.assertEqual(self.client.get(reverse("planner:goal_edit", args=[goal.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("planner:goal_delete", args=[goal.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("planner:cashflow_delete", args=[payment.pk])).status_code, 404)
        self.assertNotContains(self.client.get(reverse("planner:goals") + "?tab=manual"), "secret plans")
        self.client.post(reverse("planner:brief_delete"))
        self.assertTrue(Goal.objects.filter(pk=goal.pk).exists())
        self.assertTrue(GoalBrief.objects.filter(user=owner).exists())
