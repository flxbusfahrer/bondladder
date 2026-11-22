"""Protections of the hosted demo: access gate, cron endpoint, limits, bank-data masking, account deletion, seed."""
from datetime import date, timedelta
from decimal import Decimal
from unittest import skipUnless

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from config.env import database_from_url
from planner.models import MAX_GOALS, Goal, ImportSession, Transaction, years_from

CODE = "correct-horse-battery-staple"


@override_settings(SITE_ACCESS_CODE=CODE)
class AccessGateTests(TestCase):
    def test_every_page_redirects_to_the_gate(self):
        for path in ["/", "/accounts/login/", "/accounts/signup/", "/admin/", "/backoffice/", "/plan/goals/",
                     "/i18n/setlang/", "/ads/click/1/", "/no-such-page/"]:
            response = self.client.get(path)
            self.assertEqual(response.status_code, 302, path)
            self.assertTrue(response["Location"].startswith(reverse("access_gate")), path)

    def test_post_requests_are_blocked_too(self):
        response = self.client.post("/accounts/login/", {"username": "x", "password": "y"})
        self.assertEqual(response["Location"], reverse("access_gate"))

    def test_open_paths(self):
        for name in ["access_gate", "robots_txt", "privacy", "legal_notice"]:
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)
        self.assertEqual(self.client.get(reverse("cron_purge")).status_code, 404)  # no CRON_SECRET set

    def test_similar_paths_are_not_open(self):
        self.assertEqual(self.client.get("/robots.txtX").status_code, 302)
        self.assertEqual(self.client.get("/access/x").status_code, 302)

    def test_right_code_opens_the_site(self):
        response = self.client.post(reverse("access_gate"), {"code": CODE, "next": "/accounts/login/"})
        self.assertRedirects(response, "/accounts/login/")
        self.assertEqual(self.client.get("/accounts/login/").status_code, 200)

    def test_wrong_code_and_code_in_url_are_rejected(self):
        self.client.post(reverse("access_gate"), {"code": "wrong"})
        self.assertEqual(self.client.get("/").status_code, 302)
        self.client.get(reverse("access_gate") + "?code=" + CODE)
        self.assertEqual(self.client.get("/").status_code, 302)

    def test_external_next_is_ignored(self):
        response = self.client.post(reverse("access_gate"), {"code": CODE, "next": "//evil.example/"})
        self.assertRedirects(response, "/", fetch_redirect_response=False)

    def test_changing_the_code_locks_everyone_out(self):
        self.client.post(reverse("access_gate"), {"code": CODE})
        with self.settings(SITE_ACCESS_CODE="a-completely-new-code"):
            self.assertEqual(self.client.get("/").status_code, 302)

    @override_settings(SITE_ACCESS_CODE="")
    def test_gate_is_off_locally(self):
        self.assertEqual(self.client.get("/").status_code, 200)


class CronPurgeTests(TestCase):
    def setUp(self):
        user = User.objects.create_user("u", password="x")
        old = ImportSession.objects.create(user=user)
        ImportSession.objects.filter(pk=old.pk).update(created_at=timezone.now() - timedelta(hours=25))
        ImportSession.objects.create(user=user)

    def test_no_secret_configured_means_404(self):
        self.assertEqual(self.client.get(reverse("cron_purge"), HTTP_AUTHORIZATION="Bearer ").status_code, 404)

    @override_settings(CRON_SECRET="s3cret-s3cret-s3cret")
    def test_wrong_secret_is_refused(self):
        self.assertEqual(self.client.get(reverse("cron_purge")).status_code, 401)
        self.assertEqual(self.client.get(reverse("cron_purge"), HTTP_AUTHORIZATION="Bearer nope").status_code, 401)
        self.assertEqual(ImportSession.objects.count(), 2)

    @override_settings(CRON_SECRET="s3cret-s3cret-s3cret")
    def test_right_secret_purges_stale_bank_data(self):
        response = self.client.get(reverse("cron_purge"), HTTP_AUTHORIZATION="Bearer s3cret-s3cret-s3cret")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(ImportSession.objects.count(), 1)


class LimitTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("u", password="x")
        self.client.force_login(self.user)

    def post_goal(self, target):
        return self.client.post(reverse("planner:goals"), {
            "goal-name": "Far away", "goal-amount": "1000", "goal-target_date": target.isoformat(),
            "goal-liquidity": "locked", "goal-priority": "2",
        })

    def test_goal_date_at_most_40_years_ahead(self):
        self.post_goal(years_from(date.today(), 41))
        self.assertFalse(Goal.objects.exists())
        self.post_goal(years_from(date.today(), 39))
        self.assertTrue(Goal.objects.exists())

    def test_number_of_goals_is_capped(self):
        Goal.objects.bulk_create([Goal(user=self.user, name=f"g{i}", amount=Decimal("100"),
                                       liquidity=Goal.Liquidity.LIQUID) for i in range(MAX_GOALS)])
        self.post_goal(date.today() + timedelta(days=400))
        self.assertEqual(Goal.objects.count(), MAX_GOALS)

    def test_simulated_date_within_10_years(self):
        self.client.post(reverse("track:set_date"), {"date": "9999-12-31"})
        self.assertNotIn("sim_offset_days", self.client.session)
        self.client.post(reverse("track:set_date"), {"date": (date.today() + timedelta(days=30)).isoformat()})
        self.assertEqual(self.client.session["sim_offset_days"], 30)

    def test_redirect_after_set_date_stays_on_site(self):
        response = self.client.post(reverse("track:set_date"), {"action": "today", "next": "//evil.example/"})
        self.assertEqual(response["Location"], "/")


class BankDataTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("u", password="x")
        self.client.force_login(self.user)

    def test_unknown_layout_is_stored_masked(self):
        from django.core.files.uploadedfile import SimpleUploadedFile

        data = ("Tag;Text;Wert\n" + "".join(
            f"0{d}.10.2026;Miete DE89370400440532013000 mail@example.com;-500,00\n" for d in range(1, 8)
        )).encode()
        self.client.post(reverse("planner:import_upload"), {"file": SimpleUploadedFile("x.csv", data)})
        stored = str(ImportSession.objects.get().pending_table)
        self.assertNotIn("DE89370400440532013000", stored)
        self.assertNotIn("mail@example.com", stored)
        self.assertIn("01.10.2026", stored)
        self.assertIn("-500,00", stored)

    def test_sample_data_without_a_file(self):
        response = self.client.post(reverse("planner:import_upload"), {"sample": "sparkasse_style.csv"})
        self.assertRedirects(response, reverse("planner:import_review"))
        self.assertTrue(Transaction.objects.exists())
        self.assertEqual(self.client.get(reverse("planner:import_sample", args=["dkb_style.csv"])).status_code, 200)
        self.assertEqual(self.client.get(reverse("planner:import_sample", args=["app.sqlite3"])).status_code, 404)

    def test_at_most_three_files_per_import(self):
        url = reverse("planner:import_upload")
        self.client.post(url, {"sample": "sparkasse_style.csv"})
        for _ in range(3):
            self.client.post(url + "?add=1", {"sample": "ing_style.csv"})
        self.assertEqual(ImportSession.objects.get().file_count, 3)


class DeleteAccountTests(TestCase):
    def test_deletes_user_and_data_after_password(self):
        user = User.objects.create_user("u", password="pw-12345678")
        Goal.objects.create(user=user, name="g", amount=Decimal("100"), liquidity=Goal.Liquidity.LIQUID)
        self.client.force_login(user)
        self.client.post(reverse("delete_account"), {"password": "wrong"})
        self.assertTrue(User.objects.filter(pk=user.pk).exists())
        self.client.post(reverse("delete_account"), {"password": "pw-12345678"})
        self.assertFalse(User.objects.filter(pk=user.pk).exists())
        self.assertFalse(Goal.objects.exists())

    def test_admin_cannot_delete_itself_here(self):
        admin = User.objects.create_superuser("boss", password="pw-12345678")
        self.client.force_login(admin)
        self.client.post(reverse("delete_account"), {"password": "pw-12345678"})
        self.assertTrue(User.objects.filter(pk=admin.pk).exists())


class SeedAndConfigTests(TestCase):
    def test_production_seed_creates_no_logins(self):
        call_command("seed", production=True, verbosity=0)
        self.assertFalse(User.objects.exists())
        from ads.models import Campaign

        self.assertTrue(Campaign.objects.exists())

    def test_production_seed_refuses_reset(self):
        with self.assertRaises(CommandError):
            call_command("seed", production=True, reset=True, verbosity=0)

    def test_database_url(self):
        db = database_from_url("postgresql://us%40r:p%2Fw@ep-x-pooler.eu-central-1.aws.neon.tech/neondb"
                               "?sslmode=require&channel_binding=require")
        self.assertEqual((db["USER"], db["PASSWORD"], db["NAME"], db["PORT"]), ("us@r", "p/w", "neondb", "5432"))
        self.assertEqual(db["OPTIONS"], {"sslmode": "require", "channel_binding": "require"})
        self.assertEqual(database_from_url("postgres://u:p@h:6543/d")["OPTIONS"], {"sslmode": "require"})
        with self.assertRaises(ValueError):
            database_from_url("mysql://u:p@h/d")


@skipUnless(settings.PRODUCTION, "run with ZINSTREPPE_ENV=production and the production variables (README)")
class ProductionSettingsSmokeTests(TestCase):
    """`ZINSTREPPE_ENV=production ... manage.py test core.tests_hosting.ProductionSettingsSmokeTests`"""

    def test_https_redirect(self):
        self.assertEqual(self.client.get("/").status_code, 301)

    def test_gate_and_security_headers(self):
        response = self.client.get("/", secure=True)
        self.assertEqual(response.status_code, 302)
        gate = self.client.get(reverse("access_gate"), secure=True)
        csp = gate["Content-Security-Policy"]
        self.assertIn("script-src 'self' 'nonce-", csp)
        nonce = csp.split("'nonce-")[1].split("'")[0]
        self.assertContains(gate, f'<script nonce="{nonce}">')
        self.assertEqual(gate["X-Frame-Options"], "DENY")
        self.assertIn("max-age=86400", gate["Strict-Transport-Security"])
        self.assertEqual(gate["Referrer-Policy"], "same-origin")

    def test_local_only_routes_are_gone(self):
        self.client.post(reverse("access_gate"), {"code": settings.SITE_ACCESS_CODE}, secure=True)
        self.assertEqual(self.client.get("/", secure=True).status_code, 200)
        for path in ["/healthz", "/styleguide/", "/admin/", "/accounts/password_reset/"]:
            self.assertEqual(self.client.get(path, secure=True).status_code, 404, path)
        self.assertEqual(self.client.get(f"/{settings.ADMIN_PATH}/", secure=True).status_code, 302)  # admin login
