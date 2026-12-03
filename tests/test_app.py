"""End-to-end UI checks with Streamlit's built-in headless AppTest."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent
APP = str(ROOT / "app.py")
DISCLAIMER = "This app is not medical advice. Make your decisions together with your doctor."
UNCLEAR = "This information is not clear in the text. Ask your doctor or pharmacist."


def _w(widgets, name):
    """The widget bound to a value (choice widgets get a key per language)."""
    return next(w for w in widgets if w.key and (w.key == f"w_{name}" or w.key.startswith(f"w_{name}_")))


def _md(at):
    return "\n".join(m.value for m in at.markdown)


def _new(lang="en"):
    at = AppTest.from_file(APP, default_timeout=30)
    at.session_state["lang"] = lang  # tests check the English texts unless they say otherwise
    at.run()
    assert not at.exception
    return at


def _plan(label):
    at = _new()
    _w(at.selectbox, "sample").set_value(label).run()
    at.button[0].click().run()
    assert not at.exception
    return at


def _go(at, page):
    at.switch_page(f"views/{page}.py").run()
    assert not at.exception
    return at


def test_disclaimer_top_and_bottom_on_every_page():
    at = _plan("Sample 1: Normal discharge summary")
    for page in ["ozet", "bugun", "ilaclar", "hatirlatici", "paylas", "acil"]:
        _go(at, page)
        assert _md(at).count(DISCLAIMER) == 2, page


def test_pages_without_plan_show_empty_state():
    at = _new()
    for page in ["bugun", "ilaclar", "hatirlatici"]:
        _go(at, page)
        assert any("There is no plan yet" in i.value for i in at.info)


def test_empty_input_shows_message():
    at = _new()
    at.button[0].click().run()
    assert not at.exception
    assert any("Please paste your discharge summary" in w.value for w in at.warning)


def test_unrecognized_input_shows_message():
    at = _new()
    at.text_area[0].input("merhaba dünya").run()
    at.button[0].click().run()
    assert not at.exception
    assert any("No medicine information was found" in w.value for w in at.warning)


def test_normal_sample_today_page_is_organizer():
    at = _plan("Sample 1: Normal discharge summary")
    assert any("4 medicine(s) found" in s.value for s in at.success)
    _go(at, "bugun")
    md = _md(at)
    for label in ["Morning", "Midday", "Evening", "Night", "Metformin"]:
        assert label in md
    assert "Next medicine" in md or "Time has passed" in md
    assert len(at.checkbox) >= 8  # one per dose
    assert not any(UNCLEAR in w.value for w in at.warning)


def test_checkbox_survives_page_switch():
    at = _plan("Sample 1: Normal discharge summary")
    _go(at, "bugun")
    at.checkbox[0].check().run()
    _go(at, "ilaclar")
    _go(at, "bugun")
    assert at.checkbox[0].value is True


def test_unclear_sample_warns_on_medication_page():
    at = _plan("Sample 2: Dose / frequency unclear")
    _go(at, "ilaclar")
    assert any(UNCLEAR in w.value for w in at.warning)
    assert "Ramipril" in _md(at)


def test_red_flag_sample():
    at = _plan("Sample 3: Contains red flags")
    assert "call 112 immediately" in _md(at)
    _go(at, "bugun")
    assert "mentions emergency warning signs" in _md(at)
    _go(at, "acil")
    assert "chest pain (göğüs ağrısı)" in _md(at)


def test_calendar_download_and_bad_time_edit():
    at = _plan("Sample 1: Normal discharge summary")
    _go(at, "hatirlatici")
    assert len(at.get("download_button")) == 1
    _go(at, "ilaclar")
    at.text_input[0].input("25:99").run()
    assert any("is not a valid time" in e.value for e in at.error)
    _go(at, "hatirlatici")
    assert any("is not a valid time" in e.value for e in at.error)


def test_time_edit_changes_today_page():
    at = _plan("Sample 1: Normal discharge summary")
    _go(at, "ilaclar")
    at.text_input[0].input("07:30").run()
    _go(at, "bugun")
    assert "07:30" in _md(at)


def test_user_text_is_escaped():
    at = _new()
    at.text_area[0].input("<b>Kotu</b> 500 mg günde 1 kez tok, 5 gün").run()
    at.button[0].click().run()
    _go(at, "ilaclar")
    assert "&lt;b&gt;" in _md(at)


def _text_plan(text):
    at = _new()
    at.text_area[0].input(text).run()
    at.button[0].click().run()
    assert not at.exception
    return at


def _download_disabled(at):
    return at.get("download_button")[0].proto.disabled


# 1) No invented times
def test_frequency_only_med_has_no_times_anywhere():
    at = _text_plan("Metformin 1000 mg günde 2 kez yemekten sonra, 30 gün")
    _go(at, "ilaclar")
    assert at.text_input[0].value == ""
    assert "No time written in the text" in _md(at)
    assert any("no time written in the text" in w.value for w in at.warning)
    _go(at, "bugun")
    assert len(at.checkbox) == 0
    assert any("Medicines without a known time" in w.value for w in at.warning)
    _go(at, "hatirlatici")
    assert any("Time unknown" in i.value and "Metformin" in i.value for i in at.info)
    assert len(at.get("download_button")) == 0


def test_user_written_time_is_accepted():
    at = _text_plan("Metformin 1000 mg günde 2 kez yemekten sonra, 30 gün")
    _go(at, "ilaclar")
    at.text_input[0].input("08:00, 20:00").run()
    _go(at, "bugun")
    assert len(at.checkbox) == 2


# 2) Unreadable lines are shown
def test_unreadable_lines_are_shown_under_plan():
    at = _text_plan("Taburcu ilaçları:\nParol 500 mg 08:00, 5 gün\nParol 500 mg ve Augmentin 1000 mg, 7 gün")
    md = _md(at)
    assert "These lines could not be read" in [h.value for h in at.subheader]
    assert "Parol 500 mg ve Augmentin 1000 mg, 7 gün" in md
    assert "more than one medicine" in md
    # the header line is not listed as unreadable; it sits in a collapsed "other lines" box
    assert "Taburcu ilaçları:" in md
    assert any(e.label.startswith("Other lines") for e in at.expander)


def test_sample_headers_do_not_show_unreadable_section():
    at = _plan("Sample 1: Normal discharge summary")
    assert "These lines could not be read" not in [h.value for h in at.subheader]


# 3) Emergency wording is never reassuring
def test_no_red_flag_wording_is_not_a_guarantee():
    at = _plan("Sample 1: Normal discharge summary")
    _go(at, "acil")
    assert any("This is not a guarantee" in i.value for i in at.info)
    assert "112" in _md(at)
    assert "does not mention" not in _md(at)


# 4) Confirmation before download
def test_download_needs_confirmation_and_resets_on_new_plan():
    at = _plan("Sample 1: Normal discharge summary")
    _go(at, "hatirlatici")
    assert _download_disabled(at)
    assert "Source:" in _md(at)
    at.checkbox[0].check().run()
    assert not _download_disabled(at)
    _go(at, "ozet")
    at.button[0].click().run()          # build a new plan from the same text
    _go(at, "hatirlatici")
    assert at.checkbox[0].value is False
    assert _download_disabled(at)


def test_confirmation_resets_when_times_change():
    at = _plan("Sample 1: Normal discharge summary")
    _go(at, "hatirlatici")
    at.checkbox[0].check().run()
    _go(at, "ilaclar")
    at.text_input[0].input("07:00, 19:00").run()
    _go(at, "hatirlatici")
    assert at.checkbox[0].value is False


# 5) Unknown duration is labelled
def test_unknown_duration_is_labelled():
    at = _text_plan("Coumadin 5 mg akşamları")
    _go(at, "bugun")
    assert "Duration unclear" in _md(at)


# 6) Irregular intervals are kept out of the calendar
def test_irregular_interval_warning():
    at = _text_plan("Parol 500 mg 5 saatte bir, 5 gün")
    _go(at, "hatirlatici")
    assert any("This interval cannot be shown on a calendar" in w.value for w in at.warning)
    assert len(at.get("download_button")) == 0


# 7) Relative follow-up date
def test_relative_control_warning():
    at = _plan("Sample 2: Dose / frequency unclear")
    _go(at, "hatirlatici")
    assert any("The follow-up date was not added to the calendar. Ask your doctor for the date." in w.value for w in at.warning)


# Extras requested with the fixes
def test_add_manual_medication():
    at = _plan("Sample 1: Normal discharge summary")
    _go(at, "ilaclar")
    at.selectbox(key="new_name").set_value("D vitamini")
    form_inputs = {t.label: t for t in at.text_input}
    form_inputs["Times (example: 08:00, 20:00)"].input("10:00")
    at.button(key="FormSubmitter:add_med-Add medicine").click().run()
    assert not at.exception
    assert "D vitamini" in _md(at) and "Medicine added by you" in _md(at)
    _go(at, "bugun")
    assert "D vitamini" in _md(at)


def test_weekdays_and_seven_day_table():
    at = _plan("Sample 1: Normal discharge summary")
    _go(at, "bugun")
    assert len(at.table) == 1
    _go(at, "ilaclar")
    at.multiselect[0].set_value([]).run()
    assert "No days selected" in _md(at)


def test_emergency_contacts_session_only():
    at = _new()
    _go(at, "acil")
    at.text_input[0].input("My daughter Ayşe")
    at.text_input[1].input("0555 000 00 00")
    at.button(key="FormSubmitter:contact_form-Add number").click().run()
    assert not at.exception
    assert any("My daughter Ayşe" in b.proto.label for b in at.get("link_button"))
    at.text_input[0].input("X")
    at.text_input[1].input("abc")
    at.button(key="FormSubmitter:contact_form-Add number").click().run()
    assert any("is not valid" in e.value for e in at.error)


def test_country_changes_emergency_number_and_contact_format():
    at = _plan("Sample 3: Contains red flags")
    _w(at.selectbox, "country").set_value("US").run()
    assert "call 911 immediately" in _md(at)
    _go(at, "acil")
    assert any("Call 911" in b.proto.label for b in at.get("link_button"))
    at.text_input[0].input("Mom")
    at.text_input[1].input("(555) 000-0000")
    at.button(key="FormSubmitter:contact_form-Add number").click().run()
    assert any(b.proto.url == "tel:+15550000000" for b in at.get("link_button"))


# Medicine page details
def test_medicine_card_shows_course_and_how_to_take():
    at = _plan("Sample 1: Normal discharge summary")
    _go(at, "ilaclar")
    md = _md(at)
    assert "How to take" in md and "Course" in md
    assert "Day 1 of 7" in md and "Last day" in md
    assert "Not stated in the text" in md  # form of Augmentin is not written


def test_medicine_page_filter_needs_attention():
    at = _plan("Sample 2: Dose / frequency unclear")
    _go(at, "ilaclar")
    _w(at.segmented_control, "med_filter").set_value("Needs attention").run()
    names = [m.value for m in at.markdown if 'class="ta-medhead"' in m.value]
    assert any("Coumadin" in n for n in names)


def test_medicine_page_filter_when_nothing_is_unclear():
    at = _plan("Sample 1: Normal discharge summary")
    _go(at, "ilaclar")
    _w(at.segmented_control, "med_filter").set_value("Needs attention").run()
    assert not [m for m in at.markdown if 'class="ta-medhead"' in m.value]
    assert any("No medicine needs attention" in s.value for s in at.success)


# Settings, music, nearby places, sample translation
def test_settings_live_in_a_small_popover():
    at = _new()
    assert any("Settings" in str(p.proto) for p in at.get("popover"))
    assert _w(at.selectbox, "country").value == "TR"
    assert at.toggle(key="w_large_text").value is False


def test_relaxing_music_is_off_by_default_and_plays_when_on():
    at = _new()
    assert len(at.get("audio")) == 0
    at.toggle(key="w_music").set_value(True).run()
    assert not at.exception
    assert len(at.get("audio")) == 1


def test_emergency_page_has_nearest_hospital_and_pharmacy_links():
    at = _new()
    _go(at, "acil")
    labels = [b.proto.label for b in at.get("link_button")]
    assert any("hospital" in l for l in labels) and any("pharmacy" in l for l in labels)


def test_sample_shows_english_translation():
    at = _new()
    _w(at.selectbox, "sample").set_value("Sample 1: Normal discharge summary").run()
    assert "DISCHARGE SUMMARY" in _md(at)
    assert at.text_area[0].label == "Discharge summary (original, in Turkish)"


def test_samples_and_source_lines_are_translated_in_german():
    at = _new("de")
    _w(at.selectbox, "sample").set_value("Sample 1: Normal discharge summary").run()
    assert "ENTLASSUNGSBERICHT" in _md(at)
    at.button[0].click().run()
    other = "".join(m.value for m in at.markdown if "ta-source" in m.value)
    assert "Patientin: Ayşe Örnek, 64 Jahre" in other  # header line shown with its German version
    _go(at, "ilaclar")
    md = _md(at)
    assert "Zeile im Bericht:" in md and "um 08:00 und 20:00 Uhr" in md
    _go(at, "paylas")
    assert "(bis " in at.code[0].value


def test_turkish_interface_needs_no_sample_translation():
    at = _new("tr")
    _w(at.selectbox, "sample").set_value("Sample 1: Normal discharge summary").run()
    assert "DISCHARGE SUMMARY" not in _md(at)
    assert at.text_area[0].label == "Taburcu özeti"


def test_share_page_questions_chart_qr():
    at = _plan("Sample 2: Dose / frequency unclear")
    _go(at, "paylas")
    md = _md(at)
    assert "How much Coraspin should I take each time?" in md
    assert '<svg' in md and 'aria-label="QR code"' in md
    assert len(at.get("download_button")) == 1


def test_today_page_has_eating_section_from_text_and_labelled_tips():
    at = _plan("Sample 1: Normal discharge summary")
    _go(at, "bugun")
    md = _md(at)
    assert "Eating and daily life" in [h.value for h in at.subheader]
    assert "Augmentin</b>: After eating" in md
    assert any(e.label == "General tips (not medical advice)" for e in at.expander)


def test_turkish_and_german_interfaces():
    for lang, title, sample, button in [("tr", "İlaçlarım", "Örnek", "Planı oluştur"),
                                        ("de", "Meine Medikamente", "Beispiel", "Plan erstellen")]:
        at = _new(lang)
        _w(at.selectbox, "sample").set_value("Sample 3: Contains red flags").run()
        at.button[0].click().run()
        assert not at.exception
        for page in ["bugun", "ilaclar", "hatirlatici", "paylas", "acil"]:
            _go(at, page)
        _go(at, "ilaclar")
        assert at.title[0].value == title
        _go(at, "acil")
        md = _md(at)
        assert "112" in md
    # Turkish interface shows the red-flag words in Turkish only
    assert "göğüs ağrısı" in _md(_go(_plan_lang("tr"), "acil"))


def _plan_lang(lang):
    at = _new(lang)
    _w(at.selectbox, "sample").set_value("Sample 3: Contains red flags").run()
    at.button[0].click().run()
    return at


def test_language_defaults_to_country():
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert at.title[0].value == "Taburcu özetinizi basit bir plana dönüştürün"
