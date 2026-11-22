"""List texts marked for translation that have no entry in locale_src/de.py, grouped by source file.

    python manage.py missing_translations           # list only
    python manage.py missing_translations --write   # append them to de.py with '' (English shown until filled in)

--write only adds lines before the closing brace of TRANSLATIONS; existing entries are never changed.
Then fill in the German texts and run `manage.py compile_translations`.
"""
import importlib
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from core.i18n_catalog import marked_texts


def missing_by_file(existing):
    seen, groups = set(existing), {}
    for path, text in marked_texts():
        if text not in seen:
            seen.add(text)
            groups.setdefault(path, []).append(text)
    return groups


class Command(BaseCommand):
    help = "List (or append with --write) marked texts that have no German entry in locale_src/de.py"

    def add_arguments(self, parser):
        parser.add_argument("--write", action="store_true", help="append the missing texts to de.py with ''")

    def handle(self, *args, write=False, **options):
        module = importlib.reload(importlib.import_module("locale_src.de"))
        groups = missing_by_file(module.TRANSLATIONS)
        total = sum(len(v) for v in groups.values())
        for path, texts in groups.items():
            self.stdout.write(f"{path}: {len(texts)}")
            for t in texts:
                self.stdout.write(f"    {t[:120]}")
        if not total:
            self.stdout.write("Every marked text has a German entry.")
            return
        if not write:
            self.stdout.write(f"{total} texts missing. Run with --write to append them to locale_src/de.py.")
            return
        de = Path(settings.BASE_DIR) / "locale_src" / "de.py"
        src = de.read_text(encoding="utf-8").rstrip()
        if not src.endswith("}"):
            raise SystemExit("locale_src/de.py doesn't end with the closing } of TRANSLATIONS; nothing written.")
        lines = []
        for path, texts in groups.items():
            lines.append(f"\n # --- {path}: fill in the German text. Empty '' = English is shown. ---")
            lines += [f" {t!r}: ''," for t in texts]
        body = src[:-1].rstrip()
        if not body.endswith(","):
            body += ","
        de.write_text(body + "\n" + "\n".join(lines) + "\n}\n", encoding="utf-8")
        self.stdout.write(f"{total} texts appended to locale_src/de.py.")
