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
