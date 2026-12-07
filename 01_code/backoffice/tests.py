import shutil
import tempfile
from decimal import Decimal
from pathlib import Path
from unittest import mock

from django.contrib.admin.models import LogEntry
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from accounts.models import Institution, User
from planner.models import Goal
from products import loader
from products.models import Broker, Product, Snapshot, UserBroker

SNAPSHOT = loader.latest_dir()
# The temporary copy gets a fixed name before the refresh test's day (2026-11-22). Using the committed folder's own
# name broke the refresh test once a newer snapshot was committed (03_input/products/2026-12-07): the "new" folder
# of the refresh was then older than the copy (same issue as products/tests/test_refresh.py).
OLD_NAME = "2026-10-28"
DEMO_FILES = ("demo_fixed_deposits.csv", "demo_call_money.csv", "bunds.csv", "etfs.csv", "brokers.csv",
              "estr_ecb.csv", "yield_curve_bundesbank.csv")


class PanelTestCase(TestCase):
    """Loads a copy of the committed demo CSVs into a temp folder; loader.PRODUCTS_DIR points there."""

    def setUp(self):
        self.base = Path(tempfile.mkdtemp())
        self.folder = self.base / OLD_NAME
        self.folder.mkdir()
        for name in DEMO_FILES:
            shutil.copy(SNAPSHOT / name, self.folder / name)
        patcher = mock.patch.object(loader, "PRODUCTS_DIR", self.base)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(shutil.rmtree, self.base)
        self.snapshot, _ = loader.load()
        self.admin = User.objects.create_superuser("boss", password="pw-boss-12345", role=User.Role.STAFF)
        self.client.force_login(self.admin)

    def product_data(self, product, **changes):
        from backoffice.forms import ProductForm
        form = ProductForm(instance=product, snapshot=product.snapshot)
        data = {}
        for name, field in form.fields.items():
            value = form.initial.get(name)
            if isinstance(value, bool):
                if value:
                    data[name] = "on"
            elif value is not None:
                data[name] = value
        data.update(changes)
        return {k: v for k, v in data.items() if v is not None}


class AccessTests(PanelTestCase):
    URLS = ["dashboard", "user_list", "product_list", "issuer_list", "broker_list", "data", "user_create",
            "product_create", "broker_create", "data_discard"]

    def test_anonymous_is_sent_to_login(self):
        self.client.logout()
        response = self.client.get(reverse("backoffice:dashboard"))
        self.assertRedirects(response, f"{reverse('login')}?next=/backoffice/", fetch_redirect_response=False)

    def test_only_superusers_get_in(self):
        bank = Institution.objects.create(name="Bank A")
        others = [
            User.objects.create_user("consumer", password="x"),
            User.objects.create_user("advertiser", password="x", role=User.Role.ADVERTISER, institution=bank),
            User.objects.create_user("staff", password="x", role=User.Role.STAFF, is_staff=True),
        ]
        for user in others:
            self.client.force_login(user)
            for name in self.URLS:
                self.assertEqual(self.client.get(reverse(f"backoffice:{name}")).status_code, 403, (user, name))
            self.assertEqual(self.client.post(reverse("backoffice:data_reload")).status_code, 403)
        self.client.force_login(self.admin)
        for name in self.URLS:
            self.assertEqual(self.client.get(reverse(f"backoffice:{name}")).status_code, 200, name)

    def test_nav_shows_panel_link_and_account_icon(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, reverse("backoffice:dashboard"))
        self.assertContains(response, 'class="account-menu"')
        self.client.logout()
        response = self.client.get(reverse("home"))
        self.assertNotContains(response, 'class="account-menu"')
        self.assertNotContains(response, reverse("backoffice:dashboard"))


class UserTests(PanelTestCase):
    def test_create_edit_and_password(self):
        response = self.client.post(reverse("backoffice:user_create"), {
            "username": "newbie", "email": "n@example.com", "role": "consumer",
            "password1": "a-long-pass-123", "password2": "a-long-pass-123",
        })
        self.assertRedirects(response, reverse("backoffice:user_list"))
        user = User.objects.get(username="newbie")
        self.assertTrue(user.check_password("a-long-pass-123"))
        self.assertFalse(user.is_superuser)

        self.client.post(reverse("backoffice:user_edit", args=[user.pk]), {
            "username": "newbie", "email": "new@example.com", "role": "consumer", "is_active": "on"})
        user.refresh_from_db()
        self.assertEqual(user.email, "new@example.com")
        self.assertTrue(LogEntry.objects.filter(object_id=str(user.pk), action_flag=2).exists())

        self.client.post(reverse("backoffice:user_password", args=[user.pk]),
                         {"new_password1": "other-pass-456", "new_password2": "other-pass-456"})
        user.refresh_from_db()
        self.assertTrue(user.check_password("other-pass-456"))

    def test_own_password_change_keeps_session(self):
        self.client.post(reverse("backoffice:user_password", args=[self.admin.pk]),
                         {"new_password1": "fresh-pass-789", "new_password2": "fresh-pass-789"})
        self.assertEqual(self.client.get(reverse("backoffice:dashboard")).status_code, 200)

    def test_advertiser_needs_institution(self):
        user = User.objects.create_user("u", password="x")
        response = self.client.post(reverse("backoffice:user_edit", args=[user.pk]),
                                    {"username": "u", "role": "advertiser", "is_active": "on"})
        self.assertContains(response, "Advertisers must belong to an institution")

    def test_admin_rights_not_editable(self):
        user = User.objects.create_user("u", password="x")
        self.client.post(reverse("backoffice:user_edit", args=[user.pk]),
                         {"username": "u", "role": "staff", "is_active": "on", "is_superuser": "on", "is_staff": "on"})
        user.refresh_from_db()
        self.assertFalse(user.is_superuser or user.is_staff)

    def test_self_and_admin_protection(self):
        response = self.client.post(reverse("backoffice:user_edit", args=[self.admin.pk]),
                                    {"username": "boss", "role": "staff"})  # is_active unticked
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active)
        self.client.post(reverse("backoffice:user_delete", args=[self.admin.pk]))
        self.assertTrue(User.objects.filter(pk=self.admin.pk).exists())
        other = User.objects.create_superuser("boss2", password="x")
        self.client.post(reverse("backoffice:user_delete", args=[other.pk]))
        self.assertTrue(User.objects.filter(pk=other.pk).exists())

    def test_delete_shows_counts_not_content_and_needs_post(self):
        user = User.objects.create_user("saver", password="x")
        Goal.objects.create(user=user, name="Secret wedding", amount=Decimal("5000"), liquidity="liquid", priority=1)
        url = reverse("backoffice:user_delete", args=[user.pk])
        response = self.client.get(url)
        self.assertContains(response, "1 goals")
        self.assertNotContains(response, "Secret wedding")
        self.assertTrue(User.objects.filter(pk=user.pk).exists())
        self.client.post(url)
        self.assertFalse(User.objects.filter(pk=user.pk).exists())
        self.assertTrue(LogEntry.objects.filter(object_id=str(user.pk), action_flag=3).exists())

    def test_user_edit_page_hides_goal_content(self):
        user = User.objects.create_user("saver", password="x")
        Goal.objects.create(user=user, name="Secret wedding", amount=Decimal("5000"), liquidity="liquid", priority=1)
        response = self.client.get(reverse("backoffice:user_edit", args=[user.pk]))
        self.assertNotContains(response, "Secret wedding")
        self.assertNotContains(response, "pbkdf2")  # no password hash


class ProductTests(PanelTestCase):
    def setUp(self):
        super().setUp()
        self.product = self.snapshot.products.filter(type="fixed_deposit").first()

    def test_list_search_and_sort(self):
        response = self.client.get(reverse("backoffice:product_list"), {"q": self.product.issuer, "sort": "-yield_pa"})
        self.assertContains(response, self.product.name)
        # Unknown sort keys fall back to the default instead of reaching the ORM.
        self.assertEqual(self.client.get(reverse("backoffice:product_list"), {"sort": "snapshot__content_hash"}).status_code, 200)

    def test_edit_clears_ladder_cache_and_logs(self):
        cache.set("ladder:x", "stale")
        response = self.client.post(reverse("backoffice:product_edit", args=[self.product.pk]),
                                    self.product_data(self.product, yield_pa="3.1234"))
        self.assertRedirects(response, reverse("backoffice:product_list"))
        self.product.refresh_from_db()
        self.assertEqual(self.product.yield_pa, Decimal("3.1234"))
        self.assertIsNone(cache.get("ladder:x"))
        self.assertTrue(LogEntry.objects.filter(object_id=str(self.product.pk)).exists())

    def test_import_rules_apply(self):
        other = self.snapshot.products.exclude(pk=self.product.pk).first()
        url = reverse("backoffice:product_edit", args=[self.product.pk])
        response = self.client.post(url, self.product_data(self.product, product_id=other.product_id))
        self.assertContains(response, "duplicate product_id")  # form error, not a 500
        response = self.client.post(url, self.product_data(self.product, yield_pa="25"))
        self.assertContains(response, "outside")
        response = self.client.post(url, self.product_data(self.product, isin="DE0001102417"))
        self.assertContains(response, "invalid ISIN")
        response = self.client.post(url, self.product_data(self.product, tax_auto="maybe"))
        self.assertEqual(response.status_code, 200)  # not one of the engine's values

    def test_create_uses_active_snapshot(self):
        data = self.product_data(self.product, product_id="panel-1", name="Panel deposit")
        self.client.post(reverse("backoffice:product_create"), data)
        self.assertEqual(Product.objects.get(product_id="panel-1").snapshot, self.snapshot)

    def test_inactive_snapshot_is_read_only(self):
        old = Snapshot.objects.create(as_of=self.snapshot.as_of, kind="demo", content_hash="old")
        product = Product.objects.create(snapshot=old, product_id="x", type="call_money", issuer="Bank", name="Old",
                                         yield_pa=Decimal("1"))
        response = self.client.post(reverse("backoffice:product_edit", args=[product.pk]),
                                    {"name": "Changed", "product_id": "x", "type": "call_money"})
        self.assertContains(response, "read-only")
        product.refresh_from_db()
        self.assertEqual(product.name, "Old")
        self.assertEqual(self.client.post(reverse("backoffice:product_delete", args=[product.pk])).status_code, 404)

    def test_banks_page_groups_issuers(self):
        response = self.client.get(reverse("backoffice:issuer_list"))
        self.assertContains(response, self.product.issuer)
        response = self.client.get(reverse("backoffice:product_list"), {"issuer": self.product.issuer})
        self.assertContains(response, self.product.name)


class BrokerTests(PanelTestCase):
    def broker_data(self, broker, **changes):
        from backoffice.forms import BrokerForm
        form = BrokerForm(instance=broker)
        data = {n: v for n, v in form.initial.items() if n in form.fields and v is not None and not isinstance(v, bool)}
        data.update({n: "on" for n, v in form.initial.items() if n in form.fields and v is True})
        data.update(changes)
        return data

    def test_panel_edit_survives_csv_import_until_reset(self):
        broker = Broker.objects.get(name="Trade Republic")
        csv_rate = broker.cash_rate
        self.client.post(reverse("backoffice:broker_edit", args=[broker.pk]), self.broker_data(broker, cash_rate="9.999"))
        broker.refresh_from_db()
        self.assertTrue(broker.locked)
        loader.load()  # what every app start does
        broker.refresh_from_db()
        self.assertEqual(broker.cash_rate, Decimal("9.999"))
        self.client.post(reverse("backoffice:broker_reset", args=[broker.pk]))
        broker.refresh_from_db()
        self.assertFalse(broker.locked)
        self.assertEqual(broker.cash_rate, csv_rate)

    def test_reset_needs_post(self):
        broker = Broker.objects.first()
        self.assertEqual(self.client.get(reverse("backoffice:broker_reset", args=[broker.pk])).status_code, 405)

    def test_delete_shows_user_links(self):
        broker = Broker.objects.get(name="Trade Republic")
        UserBroker.objects.create(user=User.objects.create_user("u", password="x"), broker=broker)
        response = self.client.get(reverse("backoffice:broker_delete", args=[broker.pk]))
        self.assertContains(response, "1 user broker choice")
        self.assertContains(response, "comes back")
        self.client.post(reverse("backoffice:broker_delete", args=[broker.pk]))
        self.assertFalse(Broker.objects.filter(pk=broker.pk).exists())


class DataReloadTests(PanelTestCase):
    def edit_product(self):
        product = self.snapshot.products.first()
        Product.objects.filter(pk=product.pk).update(name="Edited in panel")
        return product

    def test_status_page(self):
        response = self.client.get(reverse("backoffice:data"))
        self.assertContains(response, "Up to date")
        self.assertContains(response, str(self.snapshot.row_count))

    def test_reload_keeps_product_edits_when_files_unchanged(self):
        product = self.edit_product()
        self.assertEqual(self.client.get(reverse("backoffice:data_reload")).status_code, 405)
        response = self.client.post(reverse("backoffice:data_reload"), follow=True)
        self.assertContains(response, "Product files unchanged")
        self.assertTrue(Product.objects.filter(pk=product.pk, name="Edited in panel").exists())

    def test_discard_rebuilds_products(self):
        product = self.edit_product()
        response = self.client.get(reverse("backoffice:data_discard"))
        self.assertContains(response, "Discard edits and reload")
        self.assertTrue(Product.objects.filter(pk=product.pk).exists())  # GET changes nothing
        self.client.post(reverse("backoffice:data_discard"))
        self.assertFalse(Product.objects.filter(name="Edited in panel").exists())
        self.assertTrue(Snapshot.objects.get(is_active=True).products.exists())

    def test_malformed_csv_shows_message_and_changes_nothing(self):
        path = self.folder / "demo_call_money.csv"
        lines = path.read_text(encoding="utf-8").splitlines()
        path.write_text(lines[0].replace("yield_pa", "yield_typo") + "\n" + "\n".join(lines[1:]) + "\n", encoding="utf-8")
        response = self.client.post(reverse("backoffice:data_reload"), follow=True)
        self.assertContains(response, "Reload failed")
        self.assertEqual(Snapshot.objects.get(is_active=True).pk, self.snapshot.pk)
        self.assertEqual(Snapshot.objects.count(), 1)

    def test_blocked_snapshot_is_reported_and_never_activated(self):
        path = self.folder / "demo_fixed_deposits.csv"
        lines = path.read_text(encoding="utf-8").splitlines()
        path.write_text("\n".join(lines[:5]) + "\n", encoding="utf-8")
        response = self.client.post(reverse("backoffice:data_reload"), follow=True)
        self.assertContains(response, "not activated")
        self.assertContains(response, "Blocked")
        loader.load()  # the next app start must not switch to the blocked snapshot
        self.assertEqual(Snapshot.objects.get(is_active=True).pk, self.snapshot.pk)


class RefreshButtonTests(PanelTestCase):
    """"Update Bunds & yield curve" on the Data page (products.refresh, downloads replaced by offline stand-ins)."""

    def today(self):
        from datetime import date

        return mock.patch("products.refresh.timezone.localdate", return_value=date(2026, 11, 22))

    def test_only_superusers_and_only_post(self):
        self.assertEqual(self.client.get(reverse("backoffice:data_fetch")).status_code, 405)
        self.client.force_login(User.objects.create_user("staff2", password="x", role=User.Role.STAFF, is_staff=True))
        self.assertEqual(self.client.post(reverse("backoffice:data_fetch")).status_code, 403)

    def test_button_fetches_writes_and_loads(self):
        from products.tests import refresh_fixtures as fx

        self.assertContains(self.client.get(reverse("backoffice:data")), "Update Bunds &amp; yield curve")
        cache.set("ladder:x", "stale")
        with fx.offline(shift=0.1), self.today():
            response = self.client.post(reverse("backoffice:data_fetch"), follow=True)
        self.assertContains(response, "Bunds as of 2026-11-20")
        self.assertContains(response, "Loaded")
        self.assertContains(response, "Last update:")  # the card shows refresh.json of the new folder
        self.assertTrue((self.base / "2026-11-22" / "bunds.csv").exists())
        self.assertEqual(loader.active_snapshot().as_of.isoformat(), "2026-11-22")
        self.assertIsNone(cache.get("ladder:x"))
        self.assertTrue(LogEntry.objects.filter(change_message__startswith="Update Bunds & yield curve").exists())

    def test_failure_changes_nothing(self):
        from products.tests import refresh_fixtures as fx

        with fx.offline(limit=10), self.today():
            response = self.client.post(reverse("backoffice:data_fetch"), follow=True)
        self.assertContains(response, "Update failed")
        self.assertEqual(sorted(p.name for p in self.base.iterdir()), [OLD_NAME])
        self.assertEqual(loader.active_snapshot().pk, self.snapshot.pk)
