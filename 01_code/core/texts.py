"""Language-neutral texts for results that are computed once and shown in any language.

The optimizer's result is cached without the language (planner.ladder_service.build_for), so its texts must not be
translated when they are built. `T("Planned for %(month)s (not locked)", month="Jan 2027")` stores only the English
source text (its `code`, also the key in locale_src/de.py) and the parameters. It becomes German or English when it is
turned into text, i.e. when a template renders it or json_script serialises it, under the language active then.

Rules:
- Parameters are plain, already formatted strings (amounts, dates, names) or other lazy texts.
- A literal % is written %% (the text is always %-formatted), as in the template entries of de.py.
- Don't put a lazy text into an f-string or str.join: that translates it right away. Use parameters, `+` (stays
  lazy) or `join_lazy`.
- Don't use lazy texts as identifiers (dict keys, account names, comparisons); use `code_of` for neutral sorting.
"""
from django.utils.functional import Promise
from django.utils.translation import gettext


class LazyText(Promise):
    """Base class: behaves like the str it renders to (comparison, `in`, str methods), evaluated on each use."""

    def _text(self):
        raise NotImplementedError

    def __str__(self):
        return self._text()

    def __repr__(self):
        return f"<{type(self).__name__} {self.code!r}>"

    def __eq__(self, other):
        if isinstance(other, (str, Promise)):
            return str(self) == str(other)
        return NotImplemented

    def __hash__(self):
        return hash(str(self))

    def __lt__(self, other):
        return str(self) < str(other)

    def __len__(self):
        return len(str(self))

    def __bool__(self):
        return bool(self.code)

    def __contains__(self, item):
        return str(item) in str(self)

    def __format__(self, spec):
        return format(str(self), spec)

    def __add__(self, other):
        return Joined("", [self, other])

    def __radd__(self, other):
        return Joined("", [other, self])

    def __getattr__(self, name):
        # str methods (startswith, lower, …) on the rendered text. Never for private/dunder names (pickle probes those).
        if name.startswith("_") or name in ("code", "params", "parts", "sep"):
            raise AttributeError(name)
        return getattr(str(self), name)


class T(LazyText):
    def __init__(self, code, **params):
        self.code = code
        self.params = params

    def _text(self):
        return gettext(self.code) % {k: str(v) for k, v in self.params.items()}


class Joined(LazyText):
    def __init__(self, sep, parts):
        self.sep = sep
        self.parts = list(parts)

    @property
    def code(self):
        return self.sep.join(code_of(p) for p in self.parts)

    def _text(self):
        return str(self.sep).join(str(p) for p in self.parts)


def join_lazy(sep, parts):
    """Lazy version of sep.join(parts)."""
    return Joined(sep, parts)


def code_of(value):
    """The neutral (English source) text of a lazy text, else str(value): for keys and comparisons."""
    return value.code if isinstance(value, LazyText) else str(value)


def english(value):
    """The text as it reads in English, whatever language is active: for language-independent sorting."""
    from django.utils import translation

    with translation.override(None):
        return str(value)
