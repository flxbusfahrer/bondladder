"""Finds every text marked for translation, as (source file, English text) in source order.

Templates: {% translate "…" %} and {% blocktranslate %}…{% endblocktranslate %} (msgids as Django builds them).
Python: calls _("…"), T("…", …), gettext("…"), gettext_lazy("…"), gettext_noop("…") with a literal first argument
(read with ast, so strings split over several lines count too). Used by the coverage test and
`manage.py missing_translations`.
"""
import ast
import re
from pathlib import Path

from django.conf import settings

PY_CALLS = {"_", "T", "gettext", "gettext_lazy", "gettext_noop"}
TEMPLATE_TEXT = re.compile(r'{%\s*(?:translate|trans)\s+"([^"]+)"'
                           r"|{%\s*blocktranslate[^%]*%}(.*?){%\s*endblocktranslate\s*%}", re.S)


def template_texts(src):
    for m in TEMPLATE_TEXT.finditer(src):
        if m.group(1) is not None:
            yield m.group(1).replace("%", "%%")  # {% translate %} escapes a literal % as %% in its msgid
        else:
            # blocktranslate: Django escapes a literal % as %%, then turns {{ x }} into %(x)s.
            yield re.sub(r"{{\s*(\w+)\s*}}", r"%(\1)s", m.group(2).replace("%", "%%"))


def python_texts(src):
    found = []
    for node in ast.walk(ast.parse(src)):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in PY_CALLS
                and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)):
            found.append((node.lineno, node.col_offset, node.args[0].value))
    return [text for *_, text in sorted(found)]


def source_files():
    base = Path(settings.BASE_DIR)
    templates = sorted((base / "templates").rglob("*.html"))
    python = sorted(p for p in list(base.glob("*/*.py")) + list(base.glob("*/templatetags/*.py"))
                    if "/tests" not in str(p) and "migrations" not in str(p) and p.parent.name != "locale_src")
    return base, templates, python


def marked_texts():
    """[(relative path, text)] in file and source order, duplicates included."""
    base, templates, python = source_files()
    out = []
    for path in templates:
        out += [(str(path.relative_to(base)), t) for t in template_texts(path.read_text(encoding="utf-8"))]
    for path in python:
        out += [(str(path.relative_to(base)), t) for t in python_texts(path.read_text(encoding="utf-8"))]
    return out
