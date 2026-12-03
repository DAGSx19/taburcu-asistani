"""Turn what the text says about timing into clock times. Never invents times."""
import re

INTERVAL_START_HOUR = 8

_TIME_RE = re.compile(r"^([01]?\d|2[0-3])[:.]([0-5]\d)$")


def times_for_interval(hours):
    """Times for 'every N hours', starting 08:00.

    Only for intervals that divide 24 (1, 2, 3, 4, 6, 8, 12, 24); others drift
    from day to day and can't be shown as a fixed daily schedule.
    """
    if hours is None or not (1 <= hours <= 24) or 24 % hours:
        return None
    return [f"{(INTERVAL_START_HOUR + k * hours) % 24:02d}:00" for k in range(24 // hours)]


def is_irregular_interval(med) -> bool:
    h = getattr(med, "interval_hours", None)
    return bool(h) and 24 % h != 0


def build_times(med):
    """Times that the text itself supports. None means: no time in the text.

    Order: clock times written in the line, an even "X saatte bir" interval,
    or a single named time of day (e.g. "akşam"). A bare "günde 2 kez" gives None.
    """
    if med.explicit_times:
        return list(med.explicit_times)
    if med.interval_hours:
        return times_for_interval(med.interval_hours)
    if med.time_hint:
        return [med.time_hint]
    return None


def format_times(times) -> str:
    return ", ".join(times) if times else ""


def parse_times_text(text: str):
    """Parse user-edited '08:00, 14:00'. Returns (times, error_message)."""
    if text is None or not str(text).strip():
        return [], None
    times = []
    for part in re.split(r"[,;\s]+", str(text).strip()):
        if not part:
            continue
        m = _TIME_RE.match(part)
        if not m:
            return None, f"'{part}' is not a valid time (example: 08:00)."
        times.append(f"{int(m.group(1)):02d}:{m.group(2)}")
    return times, None


# Time-of-day compartments, like a pill organizer.
SLOTS = [
    ("sabah", "Morning"),
    ("ogle", "Midday"),
    ("aksam", "Evening"),
    ("gece", "Night"),
]


def slot_for_time(t: str) -> str:
    """Map 'HH:MM' to a time-of-day compartment key."""
    hour = int(t.split(":")[0])
    if 5 <= hour < 12:
        return "sabah"
    if 12 <= hour < 17:
        return "ogle"
    if 17 <= hour < 22:
        return "aksam"
    return "gece"


def course_info(start, today, days, duration_text):
    """Where the patient is in a medicine course, from the written duration only.

    state: "active", "upcoming", "finished", "ongoing" (text says Sürekli) or
    "unknown" (no duration). No end date is ever guessed.
    """
    from datetime import timedelta
    info = {"state": "unknown", "start": start, "end": None, "day": None, "total": days, "left": None}
    if not days:
        if duration_text == "Sürekli":
            info["state"] = "ongoing"
        return info
    info["end"] = start + timedelta(days=days - 1)
    offset = (today - start).days
    if offset < 0:
        info.update(state="upcoming", left=days)
    elif offset >= days:
        info.update(state="finished", left=0)
    else:
        info.update(state="active", day=offset + 1, left=days - offset)  # left includes today
    return info
