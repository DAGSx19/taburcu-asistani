from datetime import date
from pathlib import Path

from parser import parse_discharge, parse_line

SAMPLES = Path(__file__).resolve().parent.parent / "samples"


def test_full_line():
    m = parse_line("Metformin 1000 mg günde 2 kez yemekten sonra, 30 gün")
    assert m.name == "Metformin"
    assert m.dose == "1000 mg"
    assert m.frequency == 2
    assert m.duration_days == 30
    assert m.food == "Yemekten sonra"
    assert m.unclear_fields == []


def test_x_abbreviation_and_tok():
    m = parse_line("Augmentin 1000 mg 3x1 tok karnına, 7 gün")
    assert (m.name, m.frequency, m.food) == ("Augmentin", 3, "Tok karnına")


def test_sabah_aksam():
    m = parse_line("Lasix 40 mg sabah-akşam, 10 gün")
    assert m.frequency == 2


def test_single_slot_sets_time_hint():
    m = parse_line("Atorvastatin 40 mg akşam yemekle, 90 gün")
    assert m.frequency == 1 and m.time_hint == "21:00"
    assert m.food == "Yemekle birlikte"


def test_interval():
    m = parse_line("Parol 500 mg 8 saatte bir, 5 gün")
    assert m.interval_hours == 8 and m.frequency == 3


def test_hafta_duration():
    m = parse_line("Pantoprazol 40 mg günde 1 kez aç karnına, 2 hafta")
    assert m.duration_days == 14 and m.food == "Aç karnına"


def test_missing_fields_are_none_and_unclear():
    m = parse_line("Ramipril 5 mg")
    assert m.frequency is None and m.duration_days is None and m.food is None
    assert set(m.unclear_fields) == {"frequency", "duration", "food"}


def test_ambiguous_dose_is_not_guessed():
    m = parse_line("Coumadin 5 mg yarım ya da 1 tablet akşamları")
    assert m.dose is None
    assert "dose" in m.unclear_fields


def test_dose_range_is_not_guessed():
    m = parse_line("Parol 1-2 tablet günde 3 kez tok, 5 gün")
    assert m.dose is None and "dose" in m.unclear_fields


def test_conflicting_frequency_is_unclear():
    m = parse_line("Augmentin 1000 mg 2x1 günde 3 kez, 7 gün")
    assert m.frequency is None and "frequency" in m.unclear_fields


def test_x_without_unit_leaves_dose_unclear():
    m = parse_line("Coraspin 1x1, sürekli")
    assert m.name == "Coraspin" and m.frequency == 1
    assert m.dose is None and "dose" in m.unclear_fields
    assert m.duration_text == "Sürekli" and "duration" not in m.unclear_fields


def test_as_needed():
    m = parse_line("Ventolin 2 puf gerektiğinde")
    assert m.as_needed and m.frequency is None
    assert "frequency" not in m.unclear_fields


def test_name_is_word_before_dose_skipping_form_words():
    assert parse_line("- Ventolin inhaler 2 puf günde 2 kez").name == "Ventolin"


def test_lab_values_are_not_medications():
    assert parse_line("Kreatinin 1.2 mg/dl, tansiyon 130/80 mmHg") is None


def test_turkish_uppercase_line():
    m = parse_line("PAROL 500 MG GÜNDE 3 KEZ TOK KARNINA, 5 GÜN")
    assert m.name == "PAROL" and m.frequency == 3 and m.duration_days == 5
    assert m.food == "Tok karnına"


def test_control_date_absolute_and_relative():
    r = parse_discharge("Parol 500 mg günde 3 kez tok, 5 gün\nKontrol: 15.12.2026")
    assert r.control_date == date(2026, 12, 15)
    r = parse_discharge("Kontrol: 2 hafta sonra")
    assert r.control_date is None and r.control_text == "2 hafta sonra"
    r = parse_discharge("Parol 500 mg günde 3 kez tok, 5 gün")
    assert "control_date" in r.unclear_fields


def test_bad_input_does_not_crash():
    assert parse_discharge("").medications == []
    assert parse_discharge("   \n\n").medications == []
    assert parse_discharge("lorem ipsum 12345 ???").medications == []
    assert parse_discharge("x" * 100000).medications == []
    assert parse_discharge("Kontrol: 31.02.2026").control_date is None


def test_sample_normal_is_fully_clear():
    r = parse_discharge((SAMPLES / "1_normal.txt").read_text(encoding="utf-8"))
    assert [m.name for m in r.medications] == ["Augmentin", "Metformin", "Pantoprazol", "Parol"]
    assert all(not m.unclear_fields for m in r.medications)
    assert r.control_date == date(2026, 12, 15)


def test_sample_unclear_has_warnings():
    r = parse_discharge((SAMPLES / "2_doz_net_degil.txt").read_text(encoding="utf-8"))
    assert len(r.medications) == 5
    assert any("dose" in m.unclear_fields for m in r.medications)
    assert any("frequency" in m.unclear_fields for m in r.medications)


# --- 2) unreadable lines are reported, never silently dropped -------------------

def _lines(result):
    return [u.line for u in result.unreadable_lines]


def test_unreadable_lines_are_listed():
    r = parse_discharge("Taburcu ilaçları:\nParol 500 mg günde 3 kez tok, 5 gün\nBol su için.\n"
                        "günde 2 kez tok karnına\n8 saatte bir\nLasix\n\n")
    assert [m.name for m in r.medications] == ["Parol"]
    # medicine-like lines that could not be parsed are reported ...
    assert _lines(r) == ["günde 2 kez tok karnına", "8 saatte bir", "Lasix"]
    # ... headers and narrative go to other_lines, still never silently dropped
    assert r.other_lines == ["Taburcu ilaçları:", "Bol su için."]


def test_sample_headers_are_not_reported_as_unreadable():
    for f in SAMPLES.glob("*.txt"):
        r = parse_discharge(f.read_text(encoding="utf-8"))
        assert not any(l.startswith(("TABURCU", "Hasta:", "Tanı:")) for l in _lines(r)), f.name
        assert any(l.startswith("Hasta:") for l in r.other_lines), f.name


def test_control_line_without_date_is_unreadable():
    r = parse_discharge("Kontrol: poliklinikten randevu alınız\nKontrol: 15.12.2026")
    assert r.control_date == date(2026, 12, 15)
    assert _lines(r) == ["Kontrol: poliklinikten randevu alınız"]


def test_control_line_with_date_is_not_unreadable():
    r = parse_discharge("Kontrol: 2 hafta sonra")
    assert _lines(r) == []


def test_two_drugs_on_one_line_are_flagged_not_parsed():
    r = parse_discharge("Parol 500 mg günde 3 kez ve Augmentin 1000 mg 2x1, 7 gün")
    assert r.medications == []
    assert len(r.unreadable_lines) == 1
    assert "more than one medicine" in r.unreadable_lines[0].reason


def test_one_drug_with_two_dose_units_is_not_flagged():
    r = parse_discharge("Parol 500 mg 1 tablet günde 3 kez tok, 5 gün\n"
                        "Coumadin 5 mg yarım ya da 1 tablet akşamları")
    assert [m.name for m in r.medications] == ["Parol", "Coumadin"]
    assert r.unreadable_lines == []


def test_samples_have_no_multi_drug_lines():
    for f in SAMPLES.glob("*.txt"):
        r = parse_discharge(f.read_text(encoding="utf-8"))
        assert not any("more than one" in u.reason for u in r.unreadable_lines), f.name


# --- medicine form, only when the text names it -----------------------------

from parser import medicine_form


def test_medicine_form_from_text_only():
    assert medicine_form("Coumadin 5 mg yarım ya da 1 tablet akşamları") == "Tablet"
    assert medicine_form("Ventolin 2 puf gerektiğinde") == "Inhaler (puffs)"
    assert medicine_form("Amoksisilin şurup 5 ml günde 3 kez") == "Syrup"
    assert medicine_form("Omeprazol 20 mg kapsül") == "Capsule"
    assert medicine_form("Augmentin 1000 mg 2x1") is None  # mg alone says nothing about the form
