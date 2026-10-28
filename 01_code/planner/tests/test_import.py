from datetime import date, timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from planner.models import Budget, ImportSession, StatementSummary, Transaction
from planner.statements import samples

TXS = samples.generate(date(2026, 10, 20))


class ImportFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("u", password="x")
        self.client.force_login(self.user)

    def upload(self, name, data, add=False):
        url = reverse("planner:import_upload") + ("?add=1" if add else "")
        return self.client.post(url, {"file": SimpleUploadedFile(name, data)})

    def test_upload_review_use_estimate_deletes_transactions(self):
        response = self.upload("s.csv", samples.sparkasse_style(TXS))
        self.assertRedirects(response, reverse("planner:import_review"))
        self.assertEqual(Transaction.objects.count(), sum(1 for t in TXS if not t.pending))
        review = self.client.get(reverse("planner:import_review"))
        self.assertContains(review, "Typical month")
        self.assertNotContains(review, "DE89370400440532013000")

        self.client.post(reverse("planner:import_use"), {"monthly_savings": "350"})
        budget = Budget.objects.get(user=self.user)
        self.assertEqual((budget.monthly_savings, budget.method), (350, Budget.Method.ESTIMATED))
        self.assertEqual(Transaction.objects.count(), 0)
        self.assertEqual(ImportSession.objects.count(), 0)
        summary = StatementSummary.objects.get(user=self.user)
        self.assertNotIn("Miete", str(summary.months))  # aggregates only, no descriptions

    def test_second_overlapping_file_is_deduplicated(self):
        self.upload("s.csv", samples.sparkasse_style(TXS))
        count = Transaction.objects.count()
        self.upload("s.csv", samples.sparkasse_style(TXS), add=True)
        self.assertEqual(Transaction.objects.count(), count)
        self.assertEqual(ImportSession.objects.get().file_count, 2)

    def test_review_updates_category_and_one_off(self):
        self.upload("s.csv", samples.sparkasse_style(TXS))
        t = Transaction.objects.first()
        self.client.post(reverse("planner:import_review"), {f"cat_{t.pk}": "leisure", f"oneoff_{t.pk}": "on", "savings_continue": "yes"})
        t.refresh_from_db()
        self.assertEqual((t.category, t.one_off), ("leisure", True))
        self.assertTrue(ImportSession.objects.get().savings_continue)

    def test_unknown_format_goes_through_column_mapping(self):
        data = "\n".join(["When;What;How much"] + [f"{d:%d.%m.%Y};Coffee;-3,20" for d in [date(2026, 5, 2), date(2026, 5, 3)]]).encode()
        self.assertRedirects(self.upload("x.csv", data), reverse("planner:import_map"))
        self.assertIsNotNone(ImportSession.objects.get().pending_table)
        self.client.post(reverse("planner:import_map"), {"date": "0", "description": "1", "amount": "2"})
        session = ImportSession.objects.get()
        self.assertIsNone(session.pending_table)  # raw table removed after mapping
        self.assertEqual(session.transactions.count(), 2)

    def test_bad_file_shows_message(self):
        response = self.upload("a.xls", b"\xd0\xcf\x11\xe0" + b"0" * 100)
        self.assertEqual(ImportSession.objects.count(), 0)
        self.assertIn(".xls", str(list(response.wsgi_request._messages)))

    def test_stale_imports_purged_and_scoped_per_user(self):
        self.upload("s.csv", samples.sparkasse_style(TXS))
        ImportSession.objects.update(created_at=timezone.now() - timedelta(hours=25))
        other = User.objects.create_user("other", password="x")
        self.client.force_login(other)
        self.assertRedirects(self.client.get(reverse("planner:import_review")), reverse("planner:import_upload"))
        self.assertEqual(ImportSession.objects.count(), 0)  # purged on access

    def test_other_user_cannot_see_import(self):
        self.upload("s.csv", samples.sparkasse_style(TXS))
        self.client.force_login(User.objects.create_user("other", password="x"))
        self.assertRedirects(self.client.get(reverse("planner:import_review")), reverse("planner:import_upload"))
        self.assertEqual(ImportSession.objects.count(), 1)

    def test_delete_bank_data(self):
        self.upload("s.csv", samples.sparkasse_style(TXS))
        self.client.post(reverse("planner:import_use"), {"monthly_savings": "100"})
        self.client.post(reverse("planner:bank_data_delete"))
        self.assertFalse(StatementSummary.objects.exists())
        self.assertIsNone(Budget.objects.get(user=self.user).estimated_fcf)


class EmergencyBufferSuggestionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("u", password="x")
        self.client.force_login(self.user)

    def import_and_use(self):
        self.client.post(reverse("planner:import_upload"), {"file": SimpleUploadedFile("s.csv", samples.sparkasse_style(TXS))})
        return self.client.post(reverse("planner:import_use"), {"monthly_savings": "300"}, follow=True)

    def test_buffer_of_two_months_fixed_costs_is_proposed(self):
        from planner.models import Goal

        response = self.import_and_use()
        proposal = Goal.objects.get(user=self.user, status=Goal.Status.PROPOSED)
        # sample fixed costs: rent 450 + power 45 + phone 14.99 + Netflix 13.99 + ticket 58 = 581.98 (median month)
        self.assertEqual(proposal.amount, 1200)  # 2 x 581.98 = 1163.96, rounded up to €50
        self.assertEqual((proposal.liquidity, proposal.priority, proposal.target_date), ("liquid", 1, None))
        self.assertContains(response, "Suggested for you")
        self.assertFalse(Goal.objects.filter(user=self.user, status=Goal.Status.ACTIVE).exists())  # not active until accepted

        self.import_and_use()  # a second import updates instead of duplicating
        self.assertEqual(Goal.objects.filter(user=self.user, status=Goal.Status.PROPOSED).count(), 1)

        self.client.post(reverse("planner:proposal_accept", args=[proposal.pk]))
        proposal.refresh_from_db()
        self.assertEqual(proposal.status, Goal.Status.ACTIVE)
        self.import_and_use()  # already has a buffer: no new suggestion
        self.assertFalse(Goal.objects.filter(user=self.user, status=Goal.Status.PROPOSED).exists())

    def test_dismiss_and_scoping(self):
        from planner.models import Goal

        self.import_and_use()
        proposal = Goal.objects.get(user=self.user, status=Goal.Status.PROPOSED)
        self.client.force_login(User.objects.create_user("other", password="x"))
        self.assertEqual(self.client.post(reverse("planner:proposal_accept", args=[proposal.pk])).status_code, 404)
        self.client.force_login(self.user)
        self.client.post(reverse("planner:proposal_dismiss", args=[proposal.pk]))
        self.assertFalse(Goal.objects.filter(pk=proposal.pk).exists())

    def test_adjusting_a_suggestion_activates_it(self):
        from planner.models import Goal

        self.import_and_use()
        proposal = Goal.objects.get(user=self.user, status=Goal.Status.PROPOSED)
        self.assertEqual(self.client.get(reverse("planner:goal_edit", args=[proposal.pk])).status_code, 200)
        self.client.post(reverse("planner:goal_edit", args=[proposal.pk]), {
            "goal-name": "Buffer", "goal-amount": "1500", "goal-liquidity": "liquid", "goal-priority": "1",
        })
        proposal.refresh_from_db()
        self.assertEqual((proposal.status, proposal.amount), (Goal.Status.ACTIVE, 1500))
