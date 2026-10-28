from django.core.management import call_command
from django.test import TestCase

from accounts.models import Institution, User
from ads.models import Campaign, Offer


class CoreTests(TestCase):
    def test_healthz_identifies_app(self):
        self.assertEqual(self.client.get("/healthz").json()["app"], "zinstreppe")

    def test_seed_is_idempotent(self):
        call_command("seed", verbosity=0)
        counts = [m.objects.count() for m in (User, Institution, Offer, Campaign)]
        call_command("seed", verbosity=0)
        self.assertEqual([m.objects.count() for m in (User, Institution, Offer, Campaign)], counts)
        self.assertTrue(User.objects.get(username="demo_user").check_password("demo-user-pass"))

    def test_seeded_demo_page_shows_labelled_ads(self):
        call_command("seed", verbosity=0)
        self.client.force_login(User.objects.get(username="demo_user"))
        label = '<span class="ad-label">Anzeige · Sponsored</span>'
        self.assertContains(self.client.get("/plan/overview/"), label, count=1)
        self.assertContains(self.client.get("/plan/ladder/"), label, count=1)
