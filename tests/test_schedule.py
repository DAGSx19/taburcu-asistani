from parser import parse_line
from schedule import build_times, parse_times_text, slot_for_time, times_for_interval


def test_frequency_alone_produces_no_times():
    # 1) Times are never invented from "N times a day".
    for line in ["Metformin 1000 mg günde 1 kez, 30 gün",
                 "Metformin 1000 mg günde 2 kez, 30 gün",
                 "Augmentin 1000 mg 3x1 tok, 7 gün",
                 "Parol 500 mg günde 4 kez tok, 5 gün",
                 "Lasix 40 mg sabah-akşam, 10 gün"]:
        assert build_times(parse_line(line)) is None, line


def test_explicit_times_in_text_are_used():
    assert build_times(parse_line("Metformin 1000 mg günde 2 kez 08:00 ve 20:00, 30 gün")) == ["08:00", "20:00"]
    assert build_times(parse_line("Lasix 40 mg saat 9'da, 10 gün")) == ["09:00"]
    assert build_times(parse_line("Lasix 40 mg saat 21.30'da, 10 gün")) == ["21:30"]


def test_decimal_dose_is_not_a_time():
    assert build_times(parse_line("Digoksin 0.25 mg günde 1 kez, 30 gün")) is None


def test_single_named_slot_is_used():
    assert build_times(parse_line("Atorvastatin 40 mg günde 1 kez akşam, 90 gün")) == ["21:00"]
    assert build_times(parse_line("Coumadin 5 mg akşamları, 30 gün")) == ["21:00"]


def test_even_interval_still_works():
    assert build_times(parse_line("Parol 500 mg 6 saatte bir, 5 gün")) == ["08:00", "14:00", "20:00", "02:00"]


def test_interval_from_eight():
    assert times_for_interval(8) == ["08:00", "16:00", "00:00"]
    assert times_for_interval(12) == ["08:00", "20:00"]
    assert times_for_interval(0) is None
    for h in (1, 2, 3, 4, 6, 8, 12):
        assert len(times_for_interval(h)) == 24 // h


def test_irregular_interval_gives_no_times():
    # 6) 24 is not divisible by 5 or 7: never put such a schedule on a calendar.
    assert times_for_interval(5) is None
    assert times_for_interval(7) is None
    assert build_times(parse_line("Parol 500 mg 5 saatte bir, 5 gün")) is None


def test_build_times_without_frequency_returns_none():
    assert build_times(parse_line("Ramipril 5 mg, 30 gün")) is None


def test_parse_user_times():
    assert parse_times_text("8:00, 20.30") == (["08:00", "20:30"], None)
    assert parse_times_text("") == ([], None)
    times, err = parse_times_text("25:00")
    assert times is None and err


def test_slot_for_time():
    assert [slot_for_time(t) for t in ["08:00", "14:00", "21:00", "23:00", "02:00"]] == \
        ["sabah", "ogle", "aksam", "gece", "gece"]


# --- medicine course (start, end, day X of N) -------------------------------

from datetime import date as _d

from schedule import course_info


def test_course_active():
    c = course_info(_d(2026, 12, 1), _d(2026, 12, 3), 7, "7 gün")
    assert c == {"state": "active", "start": _d(2026, 12, 1), "end": _d(2026, 12, 7), "day": 3, "total": 7, "left": 5}


def test_course_upcoming_and_finished():
    assert course_info(_d(2026, 12, 5), _d(2026, 12, 3), 7, None)["state"] == "upcoming"
    c = course_info(_d(2026, 12, 1), _d(2026, 12, 8), 7, None)
    assert c["state"] == "finished" and c["left"] == 0


def test_course_without_days_is_never_guessed():
    assert course_info(_d(2026, 12, 1), _d(2026, 12, 3), None, "Sürekli")["state"] == "ongoing"
    c = course_info(_d(2026, 12, 1), _d(2026, 12, 3), None, None)
    assert c["state"] == "unknown" and c["end"] is None
