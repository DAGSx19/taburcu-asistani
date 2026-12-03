"""Interface languages: English (source), Turkish and German.

The code is written in English and every visible text goes through t(). t()
looks the English text up in a table; texts built with values (f-strings) are
matched against templates where {} stands for a value. For HTML snippets only
the visible text between tags is translated. Anything not in the table stays in
English, so a missing entry never hides information.

The discharge summary itself is always read in Turkish (see parser.py).
"""
import re

LANGS = {"en": "English", "tr": "Türkçe", "de": "Deutsch"}
SPEECH = {"en": "en-US", "tr": "tr-TR", "de": "de-DE"}
COUNTRY_LANG = {"TR": "tr", "DE": "de", "AT": "de"}

LANG = "en"  # set by app.py at the start of every run


def lang_for(choice: str, country_code: str) -> str:
    if choice in LANGS:
        return choice
    return COUNTRY_LANG.get(country_code, "en")


def _load():
    from i18n_data import DE, TR
    return {"tr": TR, "de": DE}


_TABLES = None
_TEMPLATES = {}


def _table(lang):
    global _TABLES
    if _TABLES is None:
        _TABLES = _load()
    return _TABLES.get(lang, {})


def _templates(lang):
    if lang not in _TEMPLATES:
        out = []
        for key, val in _table(lang).items():
            if "{}" in key:
                parts = [re.escape(p) for p in key.split("{}")]
                rx = re.compile("^" + "(.*?)".join(parts) + "$", re.S)
                out.append((rx, val))
        # longer (more specific) templates first
        out.sort(key=lambda x: -len(x[0].pattern))
        _TEMPLATES[lang] = out
    return _TEMPLATES[lang]


def _plain(s: str, lang: str, depth: int = 0) -> str:
    if not s or depth > 4:
        return s
    core = s.strip()
    if not core:
        return s
    lead, trail = s[:len(s) - len(s.lstrip())], s[len(s.rstrip()):]
    table = _table(lang)
    if core in table:
        return lead + table[core] + trail
    for rx, val in _templates(lang):
        m = rx.match(core)
        if m:
            vals = [_plain(g, lang, depth + 1) for g in m.groups()]
            return lead + val.format(*vals) + trail
    m = _PREFIX.match(core)  # an icon in front: "⚠️ This app ..."
    if m:
        rest = _plain(m.group(2), lang, depth + 1)
        if rest != m.group(2):
            return lead + m.group(1) + rest + trail
    sentences = _SENTENCE.split(core)  # several texts joined together
    if len(sentences) > 1:
        out = [_plain(x, lang, depth + 1) for x in sentences]
        if out != sentences:
            return lead + " ".join(out) + trail
    if ", " in core and depth > 0:
        return lead + ", ".join(_plain(p, lang, depth + 1) for p in core.split(", ")) + trail
    return s


_PREFIX = re.compile(r"^([^\w\"'(*\[{-]+\s+)(.+)$", re.S)
_SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z\"*])")


_TEXT_NODE = re.compile(r">([^<>]+)<")


def t(s, lang: str | None = None):
    """Translate an English UI text into the current language."""
    lang = lang or LANG
    if lang == "en" or not isinstance(s, str) or not s:
        return s
    if "<" in s and ">" in s and not s.lstrip().startswith("<style"):
        wrapped = _TEXT_NODE.sub(lambda m: ">" + _plain(m.group(1), lang) + "<", ">" + s + "<")
        return wrapped[1:-1]
    return _plain(s, lang)
