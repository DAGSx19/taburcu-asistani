from datetime import date, datetime, timezone

from ics_export import build_ics, fold_line

NOW = datetime(2026, 12, 3, 12, 0, tzinfo=timezone.utc)


def _unfold(ics):
    return ics.replace("\r\n ", "")


def test_rfc5545_structure():
    items = [{"name": "Metformin", "dose": "1000 mg", "food": "Yemekten sonra",
              "times": ["09:00", "21:00"], "days": 30}]
    ics = build_ics(items, date(2026, 12, 4), date(2026, 12, 15), now=NOW)
    assert ics.endswith("\r\n")
    assert "\n" not in ics.replace("\r\n", "")  # only CRLF line breaks
    for line in ics.split("\r\n"):
        assert len(line.encode("utf-8")) <= 75
    text = _unfold(ics)
    assert text.startswith("BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:")
    assert "TZID:Europe/Istanbul" in text
    assert text.count("BEGIN:VEVENT") == text.count("END:VEVENT") == 3
    assert "DTSTART;TZID=Europe/Istanbul:20261204T090000" in text
    assert "DTSTART;TZID=Europe/Istanbul:20261204T210000" in text
    assert text.count("RRULE:FREQ=DAILY;COUNT=30") == 2
    assert "DTSTART;VALUE=DATE:20261215" in text
    assert "DTSTAMP:20261203T120000Z" in text
    assert "Follow the instructions your doctor wrote." in text


def test_interval_wrap_goes_to_next_day():
    items = [{"name": "Parol", "dose": "500 mg", "food": None,
              "times": ["08:00", "16:00", "00:00"], "days": 5}]
    text = _unfold(build_ics(items, date(2026, 12, 4), now=NOW))
    assert "DTSTART;TZID=Europe/Istanbul:20261205T000000" in text


def test_items_without_times_or_days_are_skipped():
    items = [{"name": "A", "dose": None, "food": None, "times": [], "days": 5},
             {"name": "B", "dose": None, "food": None, "times": ["09:00"], "days": None}]
    assert "BEGIN:VEVENT" not in build_ics(items, date(2026, 12, 4), now=NOW)


def test_text_escaping():
    items = [{"name": "X;Y,Z", "dose": None, "food": None, "times": ["09:00"], "days": 1}]
    text = _unfold(build_ics(items, date(2026, 12, 4), now=NOW))
    assert r"SUMMARY:Medicine: X\;Y\,Z" in text


def test_fold_keeps_utf8_intact():
    line = "DESCRIPTION:" + "ğüşiöç" * 30
    folded = fold_line(line)
    assert folded.replace("\r\n ", "") == line
    assert all(len(p.encode("utf-8")) <= 75 for p in folded.split("\r\n"))


def test_alarm_minutes_before():
    items = [{"name": "A", "dose": None, "food": None, "times": ["09:00"], "days": 1}]
    assert "TRIGGER:-PT10M" in build_ics(items, date(2026, 12, 4), now=NOW, alarm_minutes=10)
    assert "TRIGGER:PT0S" in build_ics(items, date(2026, 12, 4), now=NOW)


def test_irregular_interval_is_never_exported():
    # 6) Even if times are supplied, a 5- or 7-hour interval is left out of the calendar.
    for h in (5, 7):
        items = [{"name": "Parol", "dose": "500 mg", "food": None, "times": ["08:00", "13:00"],
                  "days": 5, "interval_hours": h}]
        assert "BEGIN:VEVENT" not in build_ics(items, date(2026, 12, 4), now=NOW)


def test_even_interval_is_exported():
    for h in (1, 2, 3, 4, 6, 8, 12):
        items = [{"name": "Parol", "dose": "500 mg", "food": None, "times": ["08:00"],
                  "days": 5, "interval_hours": h}]
        assert "BEGIN:VEVENT" in build_ics(items, date(2026, 12, 4), now=NOW)


def test_selected_weekdays_use_weekly_rule():
    # 2026-12-04 is a Friday. Only Mondays (0) and Wednesdays (2), 14 days.
    items = [{"name": "A", "dose": None, "food": None, "times": ["09:00"], "days": 14,
              "weekdays": [0, 2]}]
    text = _unfold(build_ics(items, date(2026, 12, 4), now=NOW))
    assert "DTSTART;TZID=Europe/Istanbul:20261207T090000" in text  # first Monday
    # Last day of the course is 2026-12-17 23:59:59 Istanbul = 20:59:59 UTC.
    assert "RRULE:FREQ=WEEKLY;BYDAY=MO,WE;UNTIL=20261217T205959Z" in text


def test_no_selected_weekday_in_range_gives_no_event():
    items = [{"name": "A", "dose": None, "food": None, "times": ["09:00"], "days": 1,
              "weekdays": [0]}]
    assert "BEGIN:VEVENT" not in build_ics(items, date(2026, 12, 4), now=NOW)
