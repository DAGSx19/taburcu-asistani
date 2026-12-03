"""Red-flag keyword check for Turkish discharge texts."""
import re

# Turkish-aware lowercase that keeps string length (needed for index mapping).
_TR_UPPER_MAP = {"I": "ı", "İ": "i"}


def tr_lower(text: str) -> str:
    """Lowercase Turkish text correctly (I -> ı, İ -> i), preserving length."""
    out = []
    for ch in text:
        if ch in _TR_UPPER_MAP:
            out.append(_TR_UPPER_MAP[ch])
            continue
        low = ch.lower()
        out.append(low if len(low) == 1 else ch)
    return "".join(out)


# (display label, regex on lowercased text). Stems catch Turkish suffixes.
_FEVER = r"(3[89]|4[0-2])([.,]\d)?"
RED_FLAGS = [
    ("nefes darlığı", r"nefes\s+darl|nefes\w*\s+daral|nefes\s+nefese"),
    ("nefes alamama", r"nefes\s+alama"),
    ("nefes almakta zorluk", r"nefes\s+al\w*\s+(?:zor|güçl)"),
    ("göğüs ağrısı", r"göğ(üs|s\w*)\s+ağr"),
    ("göğüs sıkışması", r"göğ(üs|s\w*)\s+sıkış|göğ\w*\s+baskı"),
    ("bilinç kaybı", r"bilinç\s+kayb|bilincini\s+kayb"),
    ("bilinç bulanıklığı", r"bilinç\s+bulanık|bilinc\w*\s+bulan"),
    ("bayılma", r"bayıl"),
    ("yüksek ateş", r"yüksek\s+ateş|ateş\w*\s+" + _FEVER + r"(?!\d)|(?<!\d)" + _FEVER
     + r"\s*(°|derece)\s*(c\s+)?ateş"),
    ("kanama", r"kanam|\bkan\s+gel"),
    ("kan kusma", r"kan\s+kus|kusmu\w*\s+kan\b"),
    ("kanlı balgam", r"kanlı\s+balgam"),
    ("siyah dışkı", r"siyah\s+(renkli\s+)?dışkı|dışkı\w*\s+(?:\w+\s+){0,3}siyah"),
    ("şiddetli baş ağrısı", r"şiddetli\s+baş\s+ağr"),
    ("felç", r"felç|felc"),
    ("konuşma bozukluğu", r"konuşma\s+bozuk|konuşmada\s+bozul|konuşama"),
    ("güçsüzlük", r"güçsüz|kuvvet\s+kayb|\b(?:kol|bacak|yüz)\w*\s+uyuşma"),
    ("çarpıntı", r"çarpıntı|kalb\w*\s+(?:\w+\s+){0,2}hızlı\s+at"),
    ("şiddetli karın ağrısı", r"şiddetli\s+karın\s+ağr"),
    ("idrarda kan", r"idrar\w*\s+kan\b|kanlı\s+idrar"),
    ("dışkıda kan", r"dışkı\w*\s+kan\b|kanlı\s+dışkı"),
    ("idrar yapamama", r"idrar\w*\s+yapama"),
    ("bacakta şişlik", r"bacağ\w*\s+(?:\w+\s+){0,2}şiş|bacak\w*\s+(?:\w+\s+){0,2}şiş"),
    ("yüzde kayma", r"(?:yüz|ağz)\w*\s+(?:\w+\s+)?kay(?:ma|dı|ar)"),
    ("görme kaybı", r"görme\s+kayb"),
]

_COMPILED = [(label, re.compile(pattern)) for label, pattern in RED_FLAGS]

# Negation, kept conservative. A mention is only set aside when its own sentence says the
# symptom is absent, gone or in the past (e.g. "göğüs ağrısı yoktu", "kanama saptanmadı",
# "nefes darlığı geriledi", "çarpıntı şikayeti ile başvuran") AND that sentence gives no
# instruction ("acile başvurun", "112", "olursa"...). If in doubt, the warning stays: missing a
# real warning sign is worse than an extra one.
_SENTENCE_RE = re.compile(r"[^.;!?\n]+")
_NEGATION_RE = re.compile(
    r"\b(?:yok|yoktu|yoktur|olmadı|olmayan|olmamış|olmamıştır|saptanmadı|gözlenmedi|görülmedi"
    r"|izlenmedi|rastlanmadı|geçirmedi|yaşamadı|etmiyor|etmedi|tariflemiyor|tariflemedi|mevcut\s+değil"
    r"|geriledi|azaldı|düzeldi|kalmadı|başvuran|başvurdu|tarifleyen|öyküsü|nedeniyle)\b")
_ACTION_RE = re.compile(
    r"acil|112|başvur(?:un|unuz)\b|gel(?:in|iniz)\b|ara(?:yın|yınız|sın)\b|hemen|beklemeden|vakit\s+kaybetmeden"
    r"|olursa|olduğunda|halinde|\w+(?:sa|se)(?:nız|niz|nuz|nüz)?\b")


def _is_negated(sentence: str) -> bool:
    return bool(_NEGATION_RE.search(sentence)) and not _ACTION_RE.search(sentence)


def red_flag_mentions(text: str) -> tuple[list[str], list[str]]:
    """(found, set_aside): warning signs found, and those mentioned only as absent or past.

    A label is "found" if at least one mention of it is not negated; it is "set aside" only
    if every mention of it is negated. Both lists keep the fixed order of RED_FLAGS.
    """
    if not text:
        return [], []
    found, negated = set(), set()
    for m in _SENTENCE_RE.finditer(tr_lower(text)):
        sentence = m.group(0)
        for label, rx in _COMPILED:
            if rx.search(sentence):
                (negated if _is_negated(sentence) else found).add(label)
    order = [label for label, _ in RED_FLAGS]
    return ([x for x in order if x in found], [x for x in order if x in negated and x not in found])

def emergency_message(number: str = "112") -> str:
    return (f"If you have any of these symptoms, call {number} immediately "
            "or go to the nearest emergency department.")


EMERGENCY_MESSAGE = emergency_message("112")

# English names shown to the user; matching above stays on the Turkish text.
LABELS_EN = {
    "nefes darlığı": "shortness of breath",
    "nefes alamama": "inability to breathe",
    "nefes almakta zorluk": "difficulty breathing",
    "göğüs ağrısı": "chest pain",
    "göğüs sıkışması": "chest tightness",
    "bilinç kaybı": "loss of consciousness",
    "bilinç bulanıklığı": "confusion / clouded consciousness",
    "bayılma": "fainting",
    "yüksek ateş": "high fever",
    "kanama": "bleeding",
    "kan kusma": "vomiting blood",
    "kanlı balgam": "coughing up blood",
    "siyah dışkı": "black stool",
    "şiddetli baş ağrısı": "severe headache",
    "felç": "paralysis / stroke",
    "konuşma bozukluğu": "speech difficulty",
    "güçsüzlük": "weakness",
    "çarpıntı": "palpitations",
    "şiddetli karın ağrısı": "severe abdominal pain",
    "idrarda kan": "blood in the urine",
    "dışkıda kan": "blood in the stool",
    "idrar yapamama": "unable to pass urine",
    "bacakta şişlik": "swelling in a leg",
    "yüzde kayma": "drooping of the face",
    "görme kaybı": "loss of vision",
}


def display_label(label: str) -> str:
    """'shortness of breath (nefes darlığı)'; in the Turkish interface just the Turkish words."""
    import i18n
    if i18n.LANG == "tr":
        return label
    return f"{i18n.t(LABELS_EN.get(label, label))} ({label})"


def find_red_flags(text: str) -> list[str]:
    """Return red-flag labels found in text, in a fixed order, without duplicates.
    Mentions that are clearly negated or in the past are left out (see red_flag_mentions)."""
    return red_flag_mentions(text)[0]
