import json
import re
from pathlib import Path

from django.conf import settings
from django.test import TestCase
from django.urls import reverse

from accounts.models import Institution, User
from core.tour import KEYS, PAGES, TOURS, WELCOME


def tour_data(response):
    html = response.content.decode()
    m = re.search(r'<script id="tour-data" type="application/json">(.*?)</script>', html, re.S)
    return json.loads(m.group(1)) if m else None


class TourTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("tourist", password="pw-12345678")

    def setUp(self):
        self.client.force_login(self.user)

    def test_first_visit_autostarts_welcome_then_page_tour(self):
        data = tour_data(self.client.get(reverse("planner:goals")))
        self.assertEqual(data["page"], "goals")
        self.assertEqual(data["autostart"], [WELCOME, "goals"])
        self.assertEqual(set(data["tours"]), {WELCOME, "goals"})

    def test_seen_tours_do_not_autostart_but_help_button_stays(self):
        self.user.tours_seen = [WELCOME, "goals"]
        self.user.save()
        response = self.client.get(reverse("planner:goals"))
        self.assertEqual(tour_data(response)["autostart"], [])
        self.assertContains(response, 'data-tour-start="goals"')

    def test_no_autostart_on_post(self):
        data = tour_data(self.client.post(reverse("planner:goals"), {"name": ""}))
        self.assertEqual(data["autostart"], [])

    def test_pages_without_tour_have_no_help_button_but_keep_welcome_replay(self):
        response = self.client.get(reverse("planner:import_upload"))
        self.assertNotContains(response, 'data-tour-start="goals"')
        self.assertContains(response, 'data-tour-start="welcome"')

    def test_advertisers_get_no_tour(self):
        bank = Institution.objects.create(name="Testbank")
        ad = User.objects.create_user("bank", password="pw-12345678", role=User.Role.ADVERTISER, institution=bank)
        self.client.force_login(ad)
        self.assertIsNone(tour_data(self.client.get(reverse("planner:goals"))))

    def test_anonymous_gets_no_tour(self):
        self.client.logout()
        self.assertIsNone(tour_data(self.client.get(reverse("home"))))

    def test_german_texts(self):
        data = tour_data(self.client.get(reverse("planner:goals"), headers={"accept-language": "de"}))
        self.assertEqual(data["tours"][WELCOME][0]["title"], "Willkommen bei Zinstreppe")
        self.assertEqual(data["labels"]["next"], "Weiter")

    def test_every_step_has_text_and_every_page_key_is_known(self):
        self.assertEqual(set(PAGES.values()) | {WELCOME}, KEYS)
        for key, steps in TOURS.items():
            for step in steps:
                self.assertTrue(str(step["title"]) and str(step["text"]), key)

    def test_every_target_exists_as_data_tour_anchor_in_a_template(self):
        html = "".join(p.read_text() for p in (Path(settings.BASE_DIR) / "templates").rglob("*.html"))
        for key, steps in TOURS.items():
            for step in steps:
                if step["target"]:
                    self.assertIn(f'data-tour="{step["target"]}"', html, f"{key}: {step['target']}")


class TourSeenEndpointTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user("tourist", password="pw-12345678")
        cls.url = reverse("tour_seen")

    def test_requires_login(self):
        self.assertEqual(self.client.post(self.url, {"key": "goals"}).status_code, 302)
        self.user.refresh_from_db()
        self.assertEqual(self.user.tours_seen, [])

    def test_records_key_once(self):
        self.client.force_login(self.user)
        for _ in range(2):
            self.assertEqual(self.client.post(self.url, {"key": "goals"}).status_code, 200)
        self.user.refresh_from_db()
        self.assertEqual(self.user.tours_seen, ["goals"])

    def test_unknown_key_and_get_are_rejected(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.post(self.url, {"key": "../x"}).status_code, 400)
        self.assertEqual(self.client.get(self.url).status_code, 405)
        self.user.refresh_from_db()
        self.assertEqual(self.user.tours_seen, [])

    def test_reset_account_progress_restarts_tours(self):
        self.user.tours_seen = ["goals", WELCOME]
        self.user.save()
        self.client.force_login(self.user)
        self.client.post(reverse("track:reset_account"))
        self.user.refresh_from_db()
        self.assertEqual(self.user.tours_seen, [])
