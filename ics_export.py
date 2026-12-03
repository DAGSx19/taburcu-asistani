"""RFC 5545 calendar export (Europe/Istanbul)."""
import uuid
from datetime import date, datetime, timedelta, timezone

TZID = "Europe/Istanbul"

# Turkey uses fixed UTC+3 with no DST since 2016.
VTIMEZONE = [
    "BEGIN:VTIMEZONE",
    f"TZID:{TZID}",
    "BEGIN:STANDARD",
    "DTSTART:19700101T000000",
    "TZOFFSETFROM:+0300",
    "TZOFFSETTO:+0300",
    "TZNAME:+03",
    "END:STANDARD",
    "END:VTIMEZONE",
]

BYDAY = ["MO", "TU", "WE", "TH", "FR", "SA", "SU"]
UTC_OFFSET = timedelta(hours=3)

DISCLAIMER = "Follow the instructions your doctor wrote."


def escape_text(value: str) -> str:
    """Escape TEXT values per RFC 5545 section 3.3.11."""
    return (
        str(value)
        .replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\r\n", "\\n")
        .replace("\n", "\\n")
    )


def fold_line(line: str) -> str:
    """Fold to max 75 octets per line without splitting UTF-8 characters."""
    out, current, size = [], "", 0
    limit = 75
    for ch in line:
        n = len(ch.encode("utf-8"))
        if size + n > limit:
            out.append(current)
            current, size = " ", 1  # continuation lines start with a space
        current += ch
        size += n
    out.append(current)
    return "\r\n".join(out)


def _t(text):
    from i18n import t
    return t(text)


def _uid() -> str:
    return f"{uuid.uuid4()}@taburcu-asistani"


def _dose_events(item, start_date: date, stamp: str, alarm_minutes: int = 0):
    lines = []
    days = int(item["days"])
    weekdays = sorted(set(item.get("weekdays") or range(7)))
    prev_minutes = -1
    day_offset = 0
    for t in item["times"]:
        hh, mm = (int(x) for x in t.split(":"))
        minutes = hh * 60 + mm
        # Interval schedules wrap past midnight (e.g. 08, 16, 00): next day.
        if minutes <= prev_minutes:
            day_offset += 1
        prev_minutes = minutes
        first_day = start_date + timedelta(days=day_offset)
        if len(weekdays) == 7:
            rrule = f"RRULE:FREQ=DAILY;COUNT={days}"
        else:
            # Weekly rule limited to the course: first matching weekday .. last course day.
            last_day = first_day + timedelta(days=days - 1)
            while first_day.weekday() not in weekdays and first_day <= last_day:
                first_day += timedelta(days=1)
            if first_day > last_day:
                continue
            until = datetime.combine(last_day, datetime.max.time()).replace(microsecond=0) - UTC_OFFSET
            rrule = (f"RRULE:FREQ=WEEKLY;BYDAY={','.join(BYDAY[d] for d in weekdays)};"
                     f"UNTIL={until.strftime('%Y%m%dT%H%M%SZ')}")
        start = datetime.combine(first_day, datetime.min.time()).replace(hour=hh, minute=mm)
        summary = _t(f"Medicine: {item['name'] or _t('Medicine')}")
        if item.get("dose"):
            summary += f" {item['dose']}"
        desc_parts = []
        if item.get("food"):
            desc_parts.append(_t(f"With food: {_t(item['food'])}"))
        desc_parts.append(_t(DISCLAIMER))
        description = "\n".join(desc_parts)
        lines += [
            "BEGIN:VEVENT",
            f"UID:{_uid()}",
            f"DTSTAMP:{stamp}",
            f"DTSTART;TZID={TZID}:{start.strftime('%Y%m%dT%H%M%S')}",
            "DURATION:PT15M",
            rrule,
            f"SUMMARY:{escape_text(summary)}",
            f"DESCRIPTION:{escape_text(description)}",
            "BEGIN:VALARM",
            "ACTION:DISPLAY",
            f"TRIGGER:-PT{alarm_minutes}M" if alarm_minutes > 0 else "TRIGGER:PT0S",
            f"DESCRIPTION:{escape_text(summary)}",
            "END:VALARM",
            "END:VEVENT",
        ]
    return lines


def can_export(item) -> bool:
    """Intervals that don't divide 24 would drift day to day: never export them."""
    h = item.get("interval_hours")
    return not (h and 24 % int(h))


def build_ics(items, start_date: date, control_date: date | None = None, now=None,
              alarm_minutes: int = 0) -> str:
    """Build a calendar.

    items: dicts with name, dose, food, times (["09:00", ...]), days (int > 0) and
    optionally interval_hours (items whose interval doesn't divide 24 are skipped).
    Each dose time becomes a daily event repeated `days` times.
    alarm_minutes: reminder this many minutes before each dose (0 = at dose time).
    """
    now = now or datetime.now(timezone.utc)
    stamp = now.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Taburcu Asistani//TR",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        *VTIMEZONE,
    ]
    for item in items:
        if not can_export(item):
            continue
        if item.get("times") and int(item.get("days") or 0) > 0:
            lines += _dose_events(item, start_date, stamp, alarm_minutes)
    if control_date:
        lines += [
            "BEGIN:VEVENT",
            f"UID:{_uid()}",
            f"DTSTAMP:{stamp}",
            f"DTSTART;VALUE=DATE:{control_date.strftime('%Y%m%d')}",
            f"DTEND;VALUE=DATE:{(control_date + timedelta(days=1)).strftime('%Y%m%d')}",
            f"SUMMARY:{escape_text(_t('Follow-up appointment'))}",
            f"DESCRIPTION:{escape_text(_t('Follow-up date written in the discharge summary.') + ' ' + _t(DISCLAIMER))}",
            "END:VEVENT",
        ]
    lines.append("END:VCALENDAR")
    return "\r\n".join(fold_line(line) for line in lines) + "\r\n"
