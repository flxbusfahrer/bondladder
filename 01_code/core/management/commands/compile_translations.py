"""Build locale/<lang>/LC_MESSAGES/django.po and .mo from locale_src/<lang>.py, without GNU gettext.

The German texts live in locale_src/de.py as a plain dictionary {English text: German text}, which is easy to
review and edit. This command writes a standard .po file (for tools and review) and the compiled .mo file
Django reads. Run it after editing locale_src/de.py (the launcher and the tests run it too).
"""
import importlib
import struct
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

LANGS = ["de"]


def po_escape(text):
    return text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def write_po(path, catalog, lang):
    lines = ['msgid ""', 'msgstr ""', f'"Language: {lang}\\n"', '"MIME-Version: 1.0\\n"',
             '"Content-Type: text/plain; charset=UTF-8\\n"', '"Content-Transfer-Encoding: 8bit\\n"',
             '"Plural-Forms: nplurals=2; plural=(n != 1);\\n"', ""]
    for msgid, msgstr in catalog.items():
        lines += [f'msgid "{po_escape(msgid)}"', f'msgstr "{po_escape(msgstr)}"', ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def write_mo(path, catalog, lang):
    """GNU .mo format: header, sorted original and translated string tables (no hash table)."""
    header = (f"Language: {lang}\nMIME-Version: 1.0\nContent-Type: text/plain; charset=UTF-8\n"
              "Content-Transfer-Encoding: 8bit\nPlural-Forms: nplurals=2; plural=(n != 1);\n")
    entries = sorted({"": header, **catalog}.items())
    ids = [k.encode("utf-8") for k, _ in entries]
    strs = [v.encode("utf-8") for _, v in entries]
    n = len(entries)
    orig_start = 7 * 4
    trans_start = orig_start + n * 8
    data_start = trans_start + n * 8
    offsets, blob = [], b""
    for s in ids:
        offsets.append((len(s), data_start + len(blob)))
        blob += s + b"\0"
    trans_offsets = []
    for s in strs:
        trans_offsets.append((len(s), data_start + len(blob)))
        blob += s + b"\0"
    out = struct.pack("<7I", 0x950412DE, 0, n, orig_start, trans_start, 0, data_start)
    out += b"".join(struct.pack("<2I", *o) for o in offsets)
    out += b"".join(struct.pack("<2I", *o) for o in trans_offsets)
    path.write_bytes(out + blob)


def load_catalog(lang):
    module = importlib.import_module(f"locale_src.{lang}")
    importlib.reload(module)
    return {k: v for k, v in module.TRANSLATIONS.items() if v}


class Command(BaseCommand):
    help = "Compile locale_src/<lang>.py into locale/<lang>/LC_MESSAGES/django.po/.mo"

    def handle(self, *args, **options):
        for lang in LANGS:
            catalog = load_catalog(lang)
            folder = Path(settings.BASE_DIR) / "locale" / lang / "LC_MESSAGES"
            folder.mkdir(parents=True, exist_ok=True)
            write_po(folder / "django.po", catalog, lang)
            write_mo(folder / "django.mo", catalog, lang)
            self.stdout.write(f"{lang}: {len(catalog)} texts compiled")
