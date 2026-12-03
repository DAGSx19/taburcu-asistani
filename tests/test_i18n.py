import re

import i18n
from i18n import t
from i18n_data import ENTRIES


def test_every_translation_keeps_all_values():
    for en, tr, de in ENTRIES:
        n = en.count("{}")
        for val in (tr, de):
            assert set(map(int, re.findall(r"\{(\d+)\}", val))) == set(range(n)), en


def test_templates_and_nested_values():
    assert t("Day 2 of 7", "tr") == "7 günün 2. günü"
    assert t("in 2 weeks", "tr") == "2 hafta sonra"
    assert t("Not clear: dose, relation to food. This information is not clear in the text. Ask your doctor "
             "or pharmacist.", "tr").startswith("Net değil: doz, yemekle ilişkisi. Bu bilgi metinde net değil.")
    assert t('<p class="x">Line in the summary: Parol 500 mg</p>', "de") == \
        '<p class="x">Zeile im Bericht: Parol 500 mg</p>'
    assert t("⚠️ This app is not medical advice. Make your decisions together with your doctor.", "tr") == \
        "⚠️ Bu uygulama tıbbi tavsiye değildir. Kararlarınızı doktorunuzla birlikte verin."
    assert t("Unknown words stay as they are", "tr") == "Unknown words stay as they are"


def test_emergency_warning_is_not_softened():
    msg = "If you have any of these symptoms, call 112 immediately or go to the nearest emergency department."
    assert "hemen 112" in t(msg, "tr") and "en yakın acil servise" in t(msg, "tr")
    assert "sofort die 112" in t(msg, "de") and "Notaufnahme" in t(msg, "de")


def test_language_follows_country_unless_chosen():
    assert i18n.lang_for("auto", "TR") == "tr"
    assert i18n.lang_for("auto", "DE") == "de"
    assert i18n.lang_for("auto", "US") == "en"
    assert i18n.lang_for("en", "TR") == "en"


def _literal_ui_strings():
    """Plain string literals passed to t(...) in the app's code."""
    import ast
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    found = set()
    for path in [*root.glob("*.py"), *root.glob("views/*.py")]:
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if (isinstance(node, ast.Call) and getattr(node.func, "id", getattr(node.func, "attr", "")) in ("t", "_t")
                    and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)):
                found.add(node.args[0].value)
    return found


def test_every_ui_string_exists_in_all_three_languages():
    """Every plain UI text in the code has a Turkish and a German entry (English is the key)."""
    from i18n_data import DE, TR
    missing = [s for s in _literal_ui_strings() if s.strip() and t(s, "tr") == s and s not in TR]
    assert not missing, missing
    missing_de = [s for s in _literal_ui_strings() if s.strip() and t(s, "de") == s and s not in DE]
    assert not missing_de, missing_de


def test_every_entry_has_all_three_languages():
    for en, tr, de in ENTRIES:
        assert en.strip() and tr.strip() and de.strip(), en


def test_every_red_flag_label_is_translated():
    from redflags import LABELS_EN, RED_FLAGS
    for label, _ in RED_FLAGS:
        en = LABELS_EN[label]
        assert t(en, "tr") == label
        assert t(en, "de") != en, en
