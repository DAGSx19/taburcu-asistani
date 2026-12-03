"""Shared UI helpers: styling, session state, plan access. Input stays in memory only."""
import html
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import streamlit as st

import i18n
from i18n import t

import countries
from schedule import build_times, format_times, is_irregular_interval, parse_times_text

APP_DIR = Path(__file__).parent
ISTANBUL = timezone(timedelta(hours=3))  # fixed UTC+3, no DST; avoids tzdata on Windows

DISCLAIMER = "This app is not medical advice. Make your decisions together with your doctor."
UNCLEAR_MSG = "This information is not clear in the text. Ask your doctor or pharmacist."
DOCTOR_NOTE = "Follow the instructions your doctor wrote."
MISSING = "Not clear in the text"

FIELD_LABELS = {
    "name": "medicine name",
    "dose": "dose",
    "frequency": "how often to take it",
    "duration": "for how many days",
    "food": "relation to food",
    "control_date": "follow-up date",
}

SLOT_ICONS = {"sabah": "☀️", "ogle": "🌤️", "aksam": "🌇", "gece": "🌙"}

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# Parser output stays Turkish (it describes the Turkish text); these are display names.
FOOD_EN = {
    "Tok karnına": "After eating (on a full stomach)",
    "Aç karnına": "On an empty stomach",
    "Yemekten önce": "Before meals",
    "Yemekten sonra": "After meals",
    "Yemekle birlikte": "With meals",
}
DATE_FORMAT = "MM/DD/YYYY"

PAGES = {}  # filled by app.py: name -> st.Page, used for page links

# Palette: cool paper, navy ink, pharmacy blue; one lid colour per time of day.
CSS = """
<style>
:root {
  --ink: #14213D; --muted: #4A5568; --paper: #FBFCFD; --line: #D5DCE4;
  --blue: #0F5C8C;
  --sabah: #D9A21B; --sabah-bg: #FDF4DA;
  --ogle: #2F8A62;  --ogle-bg: #E4F3EB;
  --aksam: #3F63C8; --aksam-bg: #E8EDFB;
  --gece: #3B3486;  --gece-bg: #ECEAF7;
  --warn: #6B4200; --warn-bg: #FFF1CC; --warn-line: #C98A00;
  --danger: #A4211A; --danger-bg: #FDECEA;
}
html { font-size: __BASE__px; }
.block-container { max-width: 900px; padding-top: 4.5rem; }
h1, h2, h3 { color: var(--ink); letter-spacing: -0.01em; }
h1 { font-size: 1.9rem !important; line-height: 1.2; text-wrap: balance; overflow-wrap: break-word; hyphens: auto; }
h2, h3 { text-wrap: balance; overflow-wrap: break-word; hyphens: auto; }
[data-testid="stTopNavLinkContainer"] a p, .st-key-mobnav a p { white-space: nowrap; }
p, li, label, .stMarkdown { line-height: 1.55; }
*:focus-visible { outline: 3px solid var(--blue) !important; outline-offset: 2px; }

/* Bigger, easier tap targets */
.stButton button, .stDownloadButton button, .stLinkButton a {
  min-height: 3.1rem; padding: 0 1.4rem;
}
.stButton button p, .stDownloadButton button p, .stLinkButton a p { font-size: 1.1rem !important; font-weight: 700; }
/* Page links look like secondary buttons: easy to see and tap */
[data-testid="stPageLink"] a { border: 2px solid var(--blue); border-radius: 10px; padding: .55rem .9rem;
  background: #fff; min-height: 3rem; }
[data-testid="stPageLink"] a p { font-weight: 700; color: var(--blue); font-size: 1.05rem !important; }
[data-testid="stCheckbox"] label { gap: .6rem; }
[data-testid="stCheckbox"] label span { transform: scale(1.25); }

/* Page buttons for phones only (desktop has the top menu) */
.st-key-mobnav { display: none; }
@media (max-width: 767px) {
  .st-key-mobnav { display: flex; flex-wrap: wrap; gap: .5rem; }
  .st-key-mobnav [data-testid="stPageLink"] a { min-height: 2.6rem; padding: .3rem .7rem; }
  .block-container { padding-top: 4.2rem; }
  [data-testid="stExpandSidebarButton"] { display: none; }
}

/* Disclaimer strip */
.ta-disclaimer { border-left: 6px solid var(--warn-line); background: var(--warn-bg);
  color: var(--warn); padding: .7rem 1rem; border-radius: 6px; font-weight: 600; margin: .4rem 0 1rem; }

/* Pill organizer compartments: coloured lid on top, tinted tray */
__SLOT_RULES__

.ta-lid { display: flex; align-items: baseline; gap: .6rem; margin-bottom: .4rem; }
.ta-lid b { font-size: 1.35rem; color: var(--ink); }
.ta-lid span { color: var(--muted); }
.ta-dose { margin: .2rem 0 0; }
.ta-dose .t { font-size: 1.25rem; font-weight: 700; color: var(--ink); margin-right: .5rem; }
.ta-dose .n { font-size: 1.15rem; font-weight: 700; }
.ta-dose .d { color: var(--muted); display: block; margin-top: .1rem; }
.ta-empty { color: var(--muted); font-style: italic; }

/* Next dose */
.ta-next { background: var(--ink); color: #fff; border-radius: 16px; padding: 1.1rem 1.4rem; margin: .6rem 0 1.2rem; }
.ta-next small { display: block; opacity: .85; font-size: .95rem; }
.ta-next strong { display: block; font-size: 1.7rem; line-height: 1.25; margin-top: .2rem; }
.ta-next em { font-style: normal; opacity: .9; }

/* Time chips reuse the lid colours */
.ta-chip { display: inline-block; border-radius: 999px; padding: .1rem .7rem; margin: 0 .35rem .3rem 0;
  font-weight: 700; color: var(--ink); border: 2px solid; }
.ta-chip.sabah { border-color: var(--sabah); background: var(--sabah-bg); }
.ta-chip.ogle  { border-color: var(--ogle);  background: var(--ogle-bg); }
.ta-chip.aksam { border-color: var(--aksam); background: var(--aksam-bg); }
.ta-chip.gece  { border-color: var(--gece);  background: var(--gece-bg); }

/* Medication sheet */
div.ta-medhead { font-size: 1.6rem; font-weight: 800; color: var(--ink); margin: 0; }
div.ta-medhead span { font-weight: 600; color: var(--muted); font-size: 1.15rem; margin-left: .4rem; }
.ta-facts { display: grid; grid-template-columns: 11rem 1fr; gap: .35rem 1rem; margin: .7rem 0; }
.ta-facts dt { color: var(--muted); }
.ta-facts dd { margin: 0; font-weight: 600; color: var(--ink); }
.ta-facts dd.unclear { color: var(--warn); }
.ta-source { font-size: .95rem; color: var(--muted); border-left: 3px solid var(--line); padding-left: .7rem; }
.ta-unread-reason { font-size: .95rem; color: var(--warn); margin: -.3rem 0 .8rem .9rem; }
.ta-tag { display: inline-block; border-radius: 6px; padding: 0 .5rem; margin-left: .4rem; font-size: .9rem;
  font-weight: 700; color: var(--warn); background: var(--warn-bg); border: 1px solid var(--warn-line); }
.ta-confirm li { margin-bottom: .7rem; }
.ta-note { font-size: .95rem; color: var(--blue); font-weight: 600; }
.ta-badges { margin: .35rem 0 .2rem; display: flex; flex-wrap: wrap; gap: .4rem; }
.ta-badge { border-radius: 999px; padding: .05rem .7rem; font-size: .9rem; font-weight: 700; border: 1px solid var(--line); color: var(--muted); background: #fff; }
.ta-badge.warn { color: var(--warn); background: var(--warn-bg); border-color: var(--warn-line); }
.ta-badge.ok { color: #1d6b3a; background: #e9f6ee; border-color: #9fd3b2; }
.ta-badge.course.active { color: #fff; background: var(--blue); border-color: var(--blue); }
.ta-badge.course.finished { color: var(--ink); background: var(--line); }
h4.ta-h4 { font-size: 1.05rem; color: var(--muted); font-weight: 700; margin: .6rem 0 0; padding: 0; }
h3.ta-h3 { margin-top: 1.4rem; }
.ta-facts.course { grid-template-columns: 6.5rem 1fr; }
.ta-facts small { font-weight: 500; color: var(--muted); }
.ta-stats { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: .6rem; margin: .8rem 0 1rem; }
.ta-stat { border: 2px solid var(--line); border-radius: 12px; padding: .6rem .9rem; background: #fff; }
.ta-stat b { display: block; font-size: 1.35rem; color: var(--ink); line-height: 1.25; }
.ta-stat span { color: var(--muted); font-size: .95rem; }
.ta-stat.warn { border-color: var(--warn-line); background: var(--warn-bg); }
.ta-stat.warn b { color: var(--warn); }
.ta-gridwrap { overflow-x: auto; margin-bottom: .6rem; }
.ta-grid { width: 100%; border-collapse: separate; border-spacing: 0; border: 2px solid var(--line); border-radius: 12px; overflow: hidden; }
.ta-grid th, .ta-grid td { padding: .5rem .7rem; border-bottom: 1px solid var(--line); text-align: left; vertical-align: middle; }
.ta-grid thead th { background: #f6f8fb; color: var(--muted); font-size: .95rem; white-space: nowrap; }
.ta-grid tbody th { color: var(--ink); font-weight: 800; white-space: nowrap; }
.ta-grid tbody tr:last-child th, .ta-grid tbody tr:last-child td { border-bottom: 0; }
.ta-grid .ta-chip { margin-bottom: 0; }
.ta-grid-none { color: var(--warn); font-style: italic; }
@media (max-width: 640px) { .ta-stats { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .ta-grid .ta-slotname { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); }
  .ta-grid th, .ta-grid td { padding: .4rem .25rem; }
  .ta-grid tbody th { font-size: .85rem; padding-left: .5rem; }
  .ta-grid thead th { text-align: center; font-size: 1.2rem; }
  .ta-grid tbody th { white-space: normal; }
  .ta-grid span.ta-chip { padding: 0 .3rem; font-size: .8rem; border-width: 1.5px; margin: 0 0 .15rem; } }
@media (max-width: 640px) { .ta-facts, .ta-facts.course { grid-template-columns: 6.5rem 1fr; gap: .3rem .6rem; } }

/* Top bar with the settings button */
.st-key-topbar { margin: -.4rem 0 .4rem; gap: .8rem; }
.ta-topinfo { color: var(--muted); font-size: .95rem; }
.ta-topinfo .short { display: none; }
@media (max-width: 640px) {
  .ta-topinfo .long { display: none; }
  .ta-topinfo .short { display: inline; }
  .st-key-topbar { flex-wrap: nowrap !important; }
}
.st-key-musicbar { max-width: 22rem; margin-left: auto; }
.ta-translation { font-size: .95rem; color: var(--ink); line-height: 1.6; }

ol.ta-questions li { margin-bottom: .5rem; font-weight: 600; }
.ta-qr svg { width: 260px; height: 260px; border: 2px solid var(--line); border-radius: 12px; }

.ta-source .ta-trans { display: block; color: var(--ink); font-style: italic; margin-top: .15rem; }
.ta-source .ta-orig { color: var(--muted); font-size: .85rem; }

/* Emergency */
.ta-sos { background: var(--danger-bg); border: 3px solid var(--danger); border-radius: 16px; padding: 1.2rem 1.4rem; color: var(--danger); }
.ta-sos strong { display: block; font-size: 1.45rem; line-height: 1.3; }
.ta-sos p { color: var(--ink); margin: .6rem 0 0; }
.ta-strip-sos { background: var(--danger); color: #fff; border-radius: 6px; padding: .6rem 1rem; font-weight: 700; margin-bottom: .6rem; }
</style>
"""

_SLOT_RULE = (".st-key-slot_{k} {{ background: var(--{k}-bg); border-top: 12px solid var(--{k}); "
              "border-radius: 14px; padding: 1rem 1.2rem 1.1rem; }}")


def inject_css(large_text: bool):
    rules = "\n".join(_SLOT_RULE.format(k=k) for k in SLOT_ICONS)
    css = CSS.replace("__BASE__", "22" if large_text else "18").replace("__SLOT_RULES__", rules)
    st.markdown(t(css), unsafe_allow_html=True)


def esc(value) -> str:
    """Escape user-derived text before putting it in HTML."""
    return html.escape(str(value)) if value is not None else ""


def disclaimer():
    st.markdown(t(f'<div class="ta-disclaimer" role="note">⚠️ {DISCLAIMER}</div>'), unsafe_allow_html=True)


# --- session state that survives page switches -------------------------------------
# Streamlit drops a widget's state when its page is not shown, so each widget mirrors
# a plain session key.

def bind(key: str, default, per_lang: bool = False):
    """Widget key for a value kept in st.session_state[key] across page switches.

    per_lang: for choice widgets whose option texts are translated. The browser keeps
    the option texts of a widget it already knows, so each language gets its own
    widget (w_<key>_<lang>), always started from the stored value.
    """
    if per_lang:
        wkey = f"w_{key}_{i18n.LANG}"
        st.session_state[wkey] = st.session_state.get(key, default)
    else:
        wkey = f"w_{key}"
        if wkey not in st.session_state:
            st.session_state[wkey] = st.session_state.get(key, default)
    st.session_state[f"_wk_{key}"] = wkey
    return wkey


def sync(key: str):
    st.session_state[key] = st.session_state[st.session_state.get(f"_wk_{key}", f"w_{key}")]


def set_value(key: str, value):
    st.session_state[key] = value
    st.session_state[st.session_state.get(f"_wk_{key}", f"w_{key}")] = value


def get_plan():
    return st.session_state.get("plan")


def start_date() -> date:
    return st.session_state.get("start_date") or today()


def today() -> date:
    return datetime.now(ISTANBUL).date()


def now_hhmm() -> str:
    return datetime.now(ISTANBUL).strftime("%H:%M")


MONTHS_TR = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim",
             "Kasım", "Aralık"]
WEEKDAYS_TR = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
MONTHS_DE = ["Jan.", "Feb.", "März", "Apr.", "Mai", "Juni", "Juli", "Aug.", "Sept.", "Okt.", "Nov.", "Dez."]
WEEKDAYS_DE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]


def weekday_name(n: int) -> str:
    return {"tr": WEEKDAYS_TR, "de": WEEKDAYS_DE}.get(i18n.LANG, WEEKDAYS)[n]


def fmt_date(d: date, weekday: bool = True) -> str:
    """'Tuesday, Dec 15, 2026' / '15 Aralık 2026, Salı' / 'Dienstag, 15. Dez. 2026'."""
    lang = i18n.LANG
    if lang == "tr":
        text = f"{d.day} {MONTHS_TR[d.month - 1]} {d.year}"
        return f"{text}, {WEEKDAYS_TR[d.weekday()]}" if weekday else text
    if lang == "de":
        text = f"{d.day}. {MONTHS_DE[d.month - 1]} {d.year}"
        return f"{WEEKDAYS_DE[d.weekday()]}, {text}" if weekday else text
    text = f"{MONTHS[d.month - 1]} {d.day}, {d.year}"
    return f"{WEEKDAYS[d.weekday()]}, {text}" if weekday else text


def food_label(food):
    return FOOD_EN.get(food, food) if food else None


_UNITS_EN = {"gün": ("day", "days"), "hafta": ("week", "weeks"), "ay": ("month", "months")}


def _amount(n: str, unit: str) -> str:
    one, many = _UNITS_EN[unit]
    return f"{n} {one if n == '1' else many}"


def duration_label(text):
    """'7 gün' -> '7 days', 'Sürekli' -> 'Ongoing'."""
    if not text:
        return None
    if text == "Sürekli":
        return "Ongoing"
    parts = text.split()
    if len(parts) == 2 and parts[1] in _UNITS_EN:
        return _amount(parts[0], parts[1])
    return text


def control_label(result):
    """English follow-up text: a date, or 'in 2 weeks' for relative ones."""
    if result.control_date:
        return fmt_date(result.control_date)
    if result.control_text:
        parts = result.control_text.split()
        if len(parts) == 3 and parts[1] in _UNITS_EN:
            return "in " + _amount(parts[0], parts[1])
        return result.control_text
    return None


def country():
    return countries.get(st.session_state.get("country", countries.DEFAULT))


def plan_meds() -> list:
    """All medications of the current plan: from the text, then added by the user."""
    plan = get_plan()
    return plan["meds"] if plan else []


def med_label(med) -> str:
    return med.name or "Medicine with unclear name"


def times_key(med) -> str:
    return f"times_{get_plan()['id']}_{med.uid}"


def days_key(med) -> str:
    return f"days_{get_plan()['id']}_{med.uid}"


def weekdays_key(med) -> str:
    return f"weekdays_{get_plan()['id']}_{med.uid}"


def med_schedule(med):
    """Effective (times, days, error) after user edits.

    Default times are only those the text supports (see schedule.build_times):
    no time in the text means an empty list, never a guessed one.
    """
    text = st.session_state.get(times_key(med), format_times(build_times(med)))
    times, err = parse_times_text(text)
    days = st.session_state.get(days_key(med), med.duration_days)
    days = int(days) if days else None
    return (times or []), days, err


def med_weekdays(med) -> list[int]:
    return list(st.session_state.get(weekdays_key(med), med.weekdays))


def frequency_label(med) -> str:
    if med.interval_hours:
        return f"Every {med.interval_hours} hours"
    if med.frequency:
        return "Once a day" if med.frequency == 1 else f"{med.frequency} times a day"
    if med.as_needed:
        return "As needed"
    if med.source == "manual":
        return "Set by you"
    return MISSING


def day_order(t: str) -> int:
    """Minutes into the dose day; after-midnight doses (00-05) come last."""
    hh, mm = (int(x) for x in t.split(":"))
    return (hh + (24 if hh < 5 else 0)) * 60 + mm


def doses_for_day(day: date):
    """Split the plan for one day: (doses, no_time, finished).

    doses: dicts with med, time, key. no_time: meds taken that day but without a
    clock time. finished: meds whose known duration is over. Meds not scheduled on
    that weekday are left out.
    """
    plan = get_plan()
    offset = (day - start_date()).days
    doses, no_time, finished = [], [], []
    if offset < 0:
        return doses, no_time, finished
    for med in plan_meds():
        times, days, err = med_schedule(med)
        if days and offset >= days:
            finished.append(med)
            continue
        if day.weekday() not in med_weekdays(med):
            continue
        if not times or err:
            no_time.append(med)
            continue
        for t in times:
            doses.append({"med": med, "time": t, "days": days,
                          "key": f"taken_{plan['id']}_{day.isoformat()}_{med.uid}_{t}"})
    doses.sort(key=lambda d: day_order(d["time"]))
    return doses, no_time, finished


NO_TIME_LABEL = "no time written in the text"
IRREGULAR_MSG = "This interval cannot be shown on a calendar. Ask your doctor or pharmacist."


def unclear_labels(med) -> list[str]:
    if med.source == "manual":
        return []
    labels = [FIELD_LABELS[f] for f in med.unclear_fields]
    if is_irregular_interval(med):
        labels.append(f"an interval of every {med.interval_hours} hours cannot be shown on a calendar")
    elif build_times(med) is None and not med.as_needed:
        labels.append(NO_TIME_LABEL)
    return labels


def need_plan() -> bool:
    """Show an empty state when no plan exists yet. Returns True if a plan exists."""
    if get_plan() is not None:
        return True
    st.info(t("There is no plan yet. Enter your discharge summary first and your plan will appear here."))
    if "ozet" in PAGES:
        st.page_link(PAGES["ozet"], label=t("Enter my discharge summary"), icon="📝")
    return False


def sos_box(red_flags):
    from redflags import display_label, emergency_message
    found = ", ".join(display_label(f) for f in red_flags)
    st.markdown(
        t(f'<div class="ta-sos" role="alert"><strong>🚨 {emergency_message(country().emergency)}</strong>'
        f"<p>Warning signs mentioned in your discharge summary: <b>{esc(found)}</b></p></div>"),
        unsafe_allow_html=True,
    )


def set_aside_note(plan):
    """Warning signs the summary mentions only as absent or in the past ("göğüs ağrısı yoktu")."""
    from redflags import display_label
    names = (plan or {}).get("red_flags_set_aside") or []
    if names:
        st.caption(t(f"Mentioned in your summary only as absent or in the past, so not shown as a warning: "
                     f"{', '.join(display_label(n) for n in names)}. "
                     f"If you have any of these now, call {country().emergency}."))


def plan_rows():
    """One row per medicine for the chart, QR and read-aloud (effective times after edits)."""
    from schedule import SLOTS, course_info, slot_for_time
    rows = []
    for med in plan_meds():
        times, days, err = med_schedule(med)
        times = [] if err else times
        if days:
            how_long = t(f"{days} day" + ("" if days == 1 else "s"))
            c = course_info(start_date(), today(), days, med.duration_text)
            how_long += t(f" (until {fmt_date(c['end'], weekday=False)})")
        else:
            how_long = t(duration_label(med.duration_text))
        rows.append({
            "name": t(med_label(med)), "dose": med.dose, "times": times,
            "by_slot": [[t for t in times if slot_for_time(t) == k] for k, _ in SLOTS],
            "food": t(food_label(med.food)), "how_long": how_long,
        })
    return rows


def questions():
    from share import doctor_questions
    plan = get_plan()
    return doctor_questions(plan_meds(), plan["result"], st.session_state.get("unreadable") or [],
                            unclear_labels, is_irregular_interval)


def read_aloud(text: str, height: int = 64):
    import streamlit.components.v1 as components
    from share import speech_html
    components.html(speech_html(text, i18n.SPEECH[i18n.LANG], t("🔊 Read aloud"), t("Stop")), height=height)


_LINE_TRANSLATIONS = {}


def line_translation(line: str):
    """English or German version of a line from the sample texts (None for other text).

    The samples ship with line-by-line translations in samples/en and samples/de.
    A text the user pastes is never translated: the app has no translation service.
    """
    lang = i18n.LANG
    if lang == "tr":
        return None
    if lang not in _LINE_TRANSLATIONS:
        table = {}
        for f in (APP_DIR / "samples").glob("*.txt"):
            other = APP_DIR / "samples" / lang / f.name
            try:
                src = f.read_text(encoding="utf-8").splitlines()
                dst = other.read_text(encoding="utf-8").splitlines()
            except OSError:
                continue
            if len(src) == len(dst):
                table.update({a.strip(): b.strip() for a, b in zip(src, dst) if a.strip()})
        _LINE_TRANSLATIONS[lang] = table
    return _LINE_TRANSLATIONS[lang].get(line.strip())


def source_html(line: str, label: str = "", tag: str = "p") -> str:
    """The original (Turkish) line, plus its translation when the line is from a sample."""
    head = f"{esc(t(label))} " if label else ""
    out = f'<{tag} class="ta-source">{head}<span lang="tr">{esc(line)}</span>'
    if i18n.LANG != "tr":
        tr_line = line_translation(line)
        if tr_line:
            out += f'<span class="ta-trans">{esc(tr_line)}</span>'
        else:
            out += f'<span class="ta-trans ta-orig">{esc(t("(original text, in Turkish)"))}</span>'
    return out + f"</{tag}>"
