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
        self.assertContains(self.client.get("/strategy/plan/"), label, count=1)


class TranslationCoverageTests(TestCase):
    """Every text marked for translation has a German entry in locale_src/de.py, and German pages render."""

    @staticmethod
    def marked_texts():
        import re
        from pathlib import Path

        from django.conf import settings

        base = Path(settings.BASE_DIR)
        texts = set()
        for path in (base / "templates").rglob("*.html"):
            src = path.read_text(encoding="utf-8")
            # {% translate %} also escapes a literal % as %% in its msgid.
            texts |= {t.replace("%", "%%") for t in re.findall(r'{%\s*(?:translate|trans)\s+"([^"]+)"', src)}
            for block in re.findall(r"{%\s*blocktranslate[^%]*%}(.*?){%\s*endblocktranslate\s*%}", src, re.S):
                # Django escapes a literal % as %% in blocktranslate msgids, then turns {{ x }} into %(x)s.
                texts.add(re.sub(r"{{\s*(\w+)\s*}}", r"%(\1)s", block.replace("%", "%%")))
        for path in list(base.glob("*/*.py")) + list(base.glob("*/templatetags/*.py")):
            if "/tests" in str(path) or "migrations" in str(path):
                continue
            texts |= set(re.findall(r'(?<![\w.])_\(\s*"((?:[^"\\]|\\.)+)"\s*\)', path.read_text(encoding="utf-8")))
        return texts

    def test_every_marked_text_has_a_german_entry(self):
        from locale_src.de import TRANSLATIONS

        missing = sorted(t for t in self.marked_texts() if t not in TRANSLATIONS)
        self.assertEqual(missing, [], f"{len(missing)} texts without German translation")

    def test_german_page_renders(self):
        from django.core.management import call_command

        call_command("compile_translations", verbosity=0)
        response = self.client.get("/", HTTP_ACCEPT_LANGUAGE="de", HTTP_HOST="localhost")
        self.assertContains(response, "So funktioniert")
        self.assertContains(response, '<html lang="de"')
        response = self.client.get("/", HTTP_ACCEPT_LANGUAGE="en", HTTP_HOST="localhost")
        self.assertContains(response, "How it works")
