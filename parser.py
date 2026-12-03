"""Regex-based extraction of medications and follow-up date from a Turkish discharge summary.

Never guesses: anything not found (or contradictory) stays None and is listed
in unclear_fields.
"""
import re
from dataclasses import dataclass, field
from datetime import date

from redflags import tr_lower

MAX_INPUT_CHARS = 20000

NUM_WORDS = {"yarım": 0.5, "bir": 1, "iki": 2, "üç": 3, "dört": 4, "beş": 5, "altı": 6}
_NUM = r"(?:\d+(?:[.,]\d+)?|\b(?:yarım|bir|iki|üç|dört)\b)"
_UNIT = r"(?:mcg|µg|mg|ml|ünite|iu|ıu|tablet|tb|kapsül|kaşık|ölçek|damla|puf|ampul|şase|gram\b|gr\b|g\b)"
_LETTERS = r"[a-zçğıöşü]"

# "500 mg", "1 tablet", "yarım tablet"; excludes lab units like "mg/dl".
DOSE_RE = re.compile(rf"(?<![\d.,])({_NUM})\s*({_UNIT}){_LETTERS}*(?!\s*/)")
# For finding two medicines in one line: a dose followed by " / " counts ("Diovan 160 mg / Concor 5 mg"),
# a lab unit such as "mg/dl" does not.
MULTI_DOSE_RE = re.compile(rf"(?<![\d.,])({_NUM})\s*({_UNIT}){_LETTERS}*(?!/)")
BARE_UNIT_RE = re.compile(r"\b(tablet|kapsül|puf|damla|ölçek)")
X_RE = re.compile(r"(?<![\d.,])([1-6])\s*[x×]\s*(\d+(?:[.,]\d+)?|yarım)(?!\d)")
FREQ_RE = re.compile(r"günde\s+(\d+|bir|iki|üç|dört|beş|altı)\s+(?:kez|kere|defa|sefer)")
# "günde bir," / "günde tek doz" / "günde 1 tablet": once a day. Only for one; "günde 2 tablet"
# could mean two at once, so it is not read as a frequency.
ONCE_RE = re.compile(r"her\s+gün\s+(?:1|bir|tek)\s+(?:doz|tablet|tb|kapsül|adet)\b|günde\s+(?:tek\s+(?:doz|sefer|kez)|(?:1|bir|tek)\s+(?:doz|tablet|tb|kapsül|adet)\b"
                     r"|(?:1|bir|tek)(?=\s*[,.;]|\s*$))")
INTERVAL_RE = re.compile(r"(\d+)\s*saatte\s+bir")
AS_NEEDED_RE = re.compile(r"gerektiğinde|gerekirse|ihtiyaç\s+halinde|ihtiyaç\s+olursa|lüzum\s+halinde")
# A condition on the medicine ("ağrı olursa", "ağrı olduğunda", "kabızlık olursa"): taken when
# needed, even if a number of times a day is also written (that is then a maximum, not a schedule).
CONDITION_RE = re.compile(r"\b(?:olursa|olduğunda|olunca)\b"
                          # "nefes darlığında", "ağrıda", "ateşte": in case of a symptom
                          r"|\b(?:ağrı|ateş|darlığ|öksürü|kabızlığ|bulantı|kusma)\w*[dt][ae]\b|\bhalinde\b")
# Schedules that are not "every day" (weekly, every other day, weekdays only, monthly). The app
# has no daily plan for these, so the frequency is left unclear instead of shown as daily.
NOT_DAILY_RE = re.compile(r"haftada|gün\s+aşırı|hafta\s+içi|hafta\s+sonu|ayda\s+(?:bir|\d)"
                          r"|\bher\s+(?:pazartesi|salı|çarşamba|perşembe|cuma|cumartesi|pazar)\b")
DURATION_RE = re.compile(r"(\d+)\s*(gün|hafta|ay)(?!d[ae])")
CONTINUOUS_RE = re.compile(r"sürekli|devamlı|ömür\s+boyu|kesilmeyecek")
AMBIGUOUS_DOSE_RE = re.compile(r"\bya\s+da\b|\bveya\b|\d\s*-\s*\d|\?")

_MEAL = r"(?:yeme[kğ]\w*|kahvaltı\w*)"
FOOD_PATTERNS = [
    # "yemekten / yemeklerden / kahvaltıdan (yarım saat) önce"
    ("Yemekten önce", re.compile(_MEAL + r"\s+(?:\S+\s+){0,2}?önce")),
    # "yemekten / yemeklerden / öğle yemeğinden sonra", "yemeklerin ardından"
    ("Yemekten sonra", re.compile(_MEAL + r"\s+(?:sonra|ardından)")),
    # "yemekle", "yemeklerle", "yemek ile", "kahvaltıda"; not "yemeklerden"
    ("Yemekle birlikte", re.compile(r"\byemekle(?:rle)?\b|\byemeklerle\b|\byemek\s+ile\b|\bkahvaltıda\b|\byeme[kğ]\w*(?:yle|yla)\b")),
    ("Tok karnına", re.compile(r"\btok\b")),
    ("Aç karnına", re.compile(r"\baç\b")),
]

SLOT_PATTERNS = [
    ("sabah", re.compile(r"\bsabah|\bkahvaltı")),
    ("öğle", re.compile(r"\böğle")),
    ("akşam", re.compile(r"\bakşam")),
    ("gece", re.compile(r"\bgece|yatmadan\s+önce|yatarken")),
]
SLOT_TIMES = {"sabah": "09:00", "öğle": "14:00", "akşam": "21:00", "gece": "22:00"}

# Clock times written in the line: "08:00", "saat 9'da", "saat 21.30".
CLOCK_RE = re.compile(r"(?<![\d.,:])([01]?\d|2[0-3]):([0-5]\d)(?!\d)")
SAAT_RE = re.compile(r"\bsaat\s+([01]?\d|2[0-3])(?:[.:]([0-5]\d))?(?![\d.,])")

DATE_RE = re.compile(r"(\d{1,2})[./-](\d{1,2})[./-](\d{4})")
RELATIVE_RE = re.compile(r"(\d+)\s*(gün|hafta|ay)\s+sonra")

_WORD_RE = re.compile(r"[A-Za-zÇĞİÖŞÜçğıöşü][\wÇĞİÖŞÜçğıöşü\-]*")
# Dosage-form words skipped when looking for the drug name.
FORM_WORDS = {"tablet", "tb", "film", "kapsül", "inhaler", "şurup", "sprey", "ampul",
              "krem", "damla", "efervesan", "flakon", "draje", "nebül", "süspansiyon", "jel",
              "pomad", "merhem", "fitil", "şase", "saşe", "diskus", "bant", "flaster"}
# Unit and route words skipped too, so "Augmentin BID 1 g" gives "Augmentin", not "g".
SKIP_NAME_WORDS = FORM_WORDS | {"g", "gr", "gram", "mg", "mcg", "ml", "iu", "im", "iv", "sc", "po", "bid"}
# Forms used without an amount ("Fucidin krem günde 2 kez"): the form word marks the medicine.
NO_AMOUNT_FORMS_RE = re.compile(r"\b(?:krem|jel|pomad|merhem)\b")
# Words that can't be a drug name: name is left unclear instead.
STOP_WORDS = {"günde", "kez", "kere", "defa", "saatte", "bir", "iki", "üç", "sabah",
              "öğle", "akşam", "gece", "tok", "aç", "ve", "ile", "her", "ilaç", "doz",
              "yarım", "olarak", "toplam", "gün", "hafta"}
# Extra words that may sit between two dose expressions of the same drug.
BETWEEN_DOSE_WORDS = STOP_WORDS | {"ya", "da", "veya", "sonra", "önce", "karnına", "yemekten",
                                   "yemekle", "yemek", "akşamları", "sabahları", "geceleri",
                                   "ardından", "artırılacak", "azaltılacak", "ise", "en", "fazla",
                                   "birlikte", "boyunca", "süreyle", "ay", "kaşık", "ölçek",
                                   "öğle", "öğlen", "öğleyin", "yatmadan", "yatarken"}


@dataclass
class Medication:
    raw_line: str
    name: str | None = None
    dose: str | None = None
    frequency: int | None = None          # times per day
    interval_hours: int | None = None     # "X saatte bir"
    as_needed: bool = False               # "gerektiğinde"
    time_hint: str | None = None          # single named slot, e.g. "akşam" -> 21:00
    explicit_times: list[str] = field(default_factory=list)  # clock times written in the line
    duration_days: int | None = None
    duration_text: str | None = None
    food: str | None = None
    unclear_fields: list[str] = field(default_factory=list)
    uid: str = ""                         # stable id for UI state
    source: str = "text"                  # "text" (from the summary) or "manual" (added by user)
    form: str | None = None               # chosen by the user for a manual medicine
    weekdays: list[int] = field(default_factory=lambda: list(range(7)))  # 0=Monday


@dataclass
class UnreadableLine:
    line: str
    reason: str


REASON_NO_MED = "No medicine information recognised."
REASON_MULTI = ("This line seems to contain more than one medicine. To avoid misreading it, the "
                "line was not added to the plan; write each medicine on its own line.")
REASON_CONTROL = "No date found in the follow-up line."


@dataclass
class ParseResult:
    medications: list[Medication] = field(default_factory=list)
    control_date: date | None = None
    control_text: str | None = None
    unclear_fields: list[str] = field(default_factory=list)
    unreadable_lines: list[UnreadableLine] = field(default_factory=list)
    other_lines: list[str] = field(default_factory=list)  # headers / narrative, no medicine signs


def _to_number(token: str):
    token = token.strip()
    if token in NUM_WORDS:
        return NUM_WORDS[token]
    try:
        return float(token.replace(",", "."))
    except ValueError:
        return None


def _extract_name(line: str, low: str, anchor: int):
    words = list(_WORD_RE.finditer(low[:anchor]))
    for w in reversed(words):
        word = w.group(0)
        if word in SKIP_NAME_WORDS or word.replace("ı", "i") in SKIP_NAME_WORDS:  # "BID" -> "bıd"
            continue
        if word in STOP_WORDS:
            return None
        return line[w.start():w.end()]
    return None


def _extract_frequency(med: Medication, low: str):
    signals = set()
    if AS_NEEDED_RE.search(low) or CONDITION_RE.search(low):
        med.as_needed = True  # a written "günde X kez" is then a maximum, not a schedule
        return
    if NOT_DAILY_RE.search(low):
        med.unclear_fields.append("frequency")
        return
    m = FREQ_RE.search(low)
    if m:
        signals.add(int(_to_number(m.group(1))))
    elif ONCE_RE.search(low):
        signals.add(1)
    m = X_RE.search(low)
    if m:
        signals.add(int(m.group(1)))
    m = INTERVAL_RE.search(low)
    interval = int(m.group(1)) if m else None
    if interval is not None and not (1 <= interval <= 24):
        med.unclear_fields.append("frequency")  # e.g. "0 saatte bir"
        return
    if interval is not None:
        signals.add(24 / interval if 24 % interval == 0 else ("interval", interval))

    slots = [name for name, rx in SLOT_PATTERNS if rx.search(low)]
    # "yemeklerden sonra ve yatarken": "meals" gives no count, so the times of day can't be counted.
    if not signals and slots and re.search(r"\byemekler", low):
        med.unclear_fields.append("frequency")
        return
    # "akşam yatarken" / "akşam yatmadan önce" is one time (bedtime), not evening + night.
    if "akşam" in slots and "gece" in slots and not re.search(r"\bgece", low):
        slots.remove("akşam")

    if len(signals) > 1:
        med.unclear_fields.append("frequency")  # contradictory signals: don't guess
        return
    if interval is not None:
        med.interval_hours = interval
        med.frequency = 24 // interval if 24 % interval == 0 else None
        return
    if signals:
        freq = int(next(iter(signals)))
        if len(slots) > 1 and len(slots) != freq:
            med.unclear_fields.append("frequency")
            return
        med.frequency = freq
    elif slots:
        med.frequency = len(slots)
    else:
        med.unclear_fields.append("frequency")
        return
    if med.frequency == 1 and len(slots) == 1:
        med.time_hint = SLOT_TIMES[slots[0]]


def _extract_explicit_times(med: Medication, low: str):
    found = []
    for m in CLOCK_RE.finditer(low):
        found.append((m.start(), f"{int(m.group(1)):02d}:{m.group(2)}"))
    for m in SAAT_RE.finditer(low):
        found.append((m.start(), f"{int(m.group(1)):02d}:{m.group(2) or '00'}"))
    times = []
    for _, t in sorted(found):
        if t not in times:
            times.append(t)
    med.explicit_times = times


def _extract_duration(med: Medication, low: str):
    # "40 mg, 5 gün sonra 20 mg, 5 gün": the dose changes part way, so no single duration is given.
    if re.search(r"\d+\s*(?:gün|hafta|ay)\s+sonra", low):
        med.unclear_fields.append("duration")
        return
    m = DURATION_RE.search(low)
    if m:
        n, unit = int(m.group(1)), m.group(2)
        if n <= 0:
            med.unclear_fields.append("duration")
            return
        if unit == "gün":
            med.duration_days, med.duration_text = n, f"{n} gün"
        elif unit == "hafta":
            med.duration_days, med.duration_text = n * 7, f"{n} hafta"
        else:
            # Months vary in length: keep the text, let the user choose calendar days.
            med.duration_text = f"{n} ay"
        return
    if CONTINUOUS_RE.search(low):
        med.duration_text = "Sürekli"
        return
    med.unclear_fields.append("duration")


def _extract_food(med: Medication, low: str):
    found = [label for label, rx in FOOD_PATTERNS if rx.search(low)]
    # "Yemekten sonra" and "Tok karnına" agree; anything else mixed is unclear.
    groups = {"Tok karnına": "after", "Yemekten sonra": "after", "Yemekle birlikte": "with",
              "Yemekten önce": "before", "Aç karnına": "before"}
    kinds = {groups[f] for f in found}
    if len(kinds) == 1:
        med.food = found[0]
    else:
        med.unclear_fields.append("food")


def has_multiple_drugs(line: str) -> bool:
    """True if a second drug name seems to start before a later dose expression."""
    low = tr_lower(line)
    spans = sorted([(m.start(), m.end()) for m in MULTI_DOSE_RE.finditer(low)]
                   + [(m.start(), m.end()) for m in X_RE.finditer(low)])
    prev_end = None
    for start, end in spans:
        if prev_end is not None and start > prev_end:
            words = [w.group(0) for w in _WORD_RE.finditer(low[prev_end:start])
                     if w.group(0) not in FORM_WORDS]
            if words and words[-1] not in BETWEEN_DOSE_WORDS:
                return True
        prev_end = end if prev_end is None else max(prev_end, end)
    return False


MED_HINT_RE = re.compile(
    r"günde\s+\S+\s+(?:kez|kere|defa|sefer)|saatte\s+bir|gerektiğinde|ihtiyaç\s+halinde"
    r"|aç\s+karn|tok\s+karn|yemekten|yemekle|\d\s*[x×]\s*\d|\b\d{1,2}[:.]\d{2}\b(?![./]\d)"
)


FORMS = [  # (Turkish word in the text, English label); first match wins
    (r"\bşurup", "Syrup"), (r"\bkapsül", "Capsule"), (r"\b(?:tablet|tb)\b|\btablet", "Tablet"),
    (r"\bpuf|\binhaler", "Inhaler (puffs)"), (r"\bdamla", "Drops"), (r"\bampul|\benjeksiyon|\biğne", "Injection"),
    (r"\bkrem|\bpomad|\bmerhem", "Cream / ointment"), (r"\bşase|\bsaşe", "Sachet"),
    (r"\bfitil", "Suppository"), (r"\bölçek|\bkaşık|\d\s*ml\b", "Liquid"),
]


def medicine_form(line: str) -> str | None:
    """The medicine's form, only if the line names it (tablet, syrup, puff...)."""
    low = tr_lower(line)
    for pattern, label in FORMS:
        if re.search(pattern, low):
            return label
    return None


def looks_like_medicine(line: str) -> bool:
    """True if a line that failed to parse may still hold medicine information.

    Signs: a dose unit, a frequency/interval/food phrase, a clock time, or a
    bare 1-2 word line (could be a medicine name). Headers ending in ':' and
    sentences ending in '.' without such signs are treated as other text.
    """
    low = tr_lower(line).strip()
    if DOSE_RE.search(low) or BARE_UNIT_RE.search(low) or MED_HINT_RE.search(low):
        return True
    words = low.split()
    return len(words) <= 2 and not low.endswith((":", ".")) and not any(c.isdigit() for c in low)


COUNT_UNITS = {"tablet", "tb", "kapsül", "kaşık", "ölçek", "damla", "puf", "ampul", "şase"}
MAX_COUNT = 20


def _different_amounts(doses) -> bool:
    """True if the same unit comes with different amounts, e.g. "sabah 2 tablet, akşam 1 tablet"
    or "24 ünite sabah, 12 ünite akşam". Listing them together would hide which goes when,
    so the dose is left unclear. "5 mg, 1 tablet" (strength and count) is fine."""
    seen = {}
    for m in doses:
        unit = "tablet" if m.group(2) == "tb" else m.group(2)
        seen.setdefault(unit, set()).add(_to_number(m.group(1)))
    return any(len(v) > 1 for v in seen.values())


def parse_line(line: str) -> Medication | None:
    """Parse one line. Returns None if the line holds no medication."""
    low = tr_lower(line)
    # "Kreon 25000 kapsül": a number this large before a count unit is a strength, not a count.
    doses = [m for m in DOSE_RE.finditer(low)
             if not (m.group(2) in COUNT_UNITS and (_to_number(m.group(1)) or 0) > MAX_COUNT)]
    x_match = X_RE.search(low)
    bare = BARE_UNIT_RE.search(low)

    anchors = [m.start() for m in doses]
    if x_match:
        anchors.append(x_match.start())
    if not anchors and bare:
        anchors.append(bare.start())
    if not anchors:
        form = NO_AMOUNT_FORMS_RE.search(low)
        if form and (FREQ_RE.search(low) or X_RE.search(low)):
            anchors.append(form.start())
    if not anchors:
        return None

    med = Medication(raw_line=line.strip())
    med.name = _extract_name(line, low, min(anchors))
    if med.name is None:
        med.unclear_fields.append("name")

    if doses and not AMBIGUOUS_DOSE_RE.search(low) and not _different_amounts(doses):
        parts = []
        for m in doses:
            text = " ".join(line[m.start():m.end()].split())
            if text not in parts:
                parts.append(text)
        med.dose = ", ".join(parts)
    else:
        med.unclear_fields.append("dose")

    _extract_explicit_times(med, low)
    _extract_frequency(med, low)
    _extract_duration(med, low)
    _extract_food(med, low)
    return med


def _control_from_line(low: str):
    """(date, text) found in a follow-up line, or (None, None)."""
    for m in DATE_RE.finditer(low):
        d, mo, y = (int(g) for g in m.groups())
        try:
            found = date(y, mo, d)
            return found, found.strftime("%d.%m.%Y")
        except ValueError:
            continue
    m = RELATIVE_RE.search(low)
    if m:
        return None, f"{m.group(1)} {m.group(2)} sonra"
    return None, None


def parse_discharge(text: str) -> ParseResult:
    """Parse a whole discharge summary. Never raises on odd input.

    Every non-empty line ends up either as a medication, as the follow-up date,
    in unreadable_lines with a reason (if it looks medicine-like), or in
    other_lines (headers and narrative).
    """
    result = ParseResult()
    if not text or not text.strip():
        return result
    text = text[:MAX_INPUT_CHARS]
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        low = tr_lower(line)
        # A medicine line that mentions "kontrolde azaltılacak" is still a medicine line.
        if "kontrol" in low and not (DOSE_RE.search(low) or X_RE.search(low)):
            found_date, found_text = _control_from_line(low)
            if found_text is None:
                result.unreadable_lines.append(UnreadableLine(line, REASON_CONTROL))
            elif result.control_text is None:
                result.control_date, result.control_text = found_date, found_text
            continue
        if has_multiple_drugs(line):
            result.unreadable_lines.append(UnreadableLine(line, REASON_MULTI))
            continue
        med = parse_line(line)
        if med is None:
            if looks_like_medicine(line):
                result.unreadable_lines.append(UnreadableLine(line, REASON_NO_MED))
            else:
                result.other_lines.append(line)
        else:
            result.medications.append(med)
    if result.control_text is None:
        result.unclear_fields.append("control_date")
    return result
