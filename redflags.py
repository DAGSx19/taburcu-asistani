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
    ("nefes darlığı", r"nefes\s+darl"),
    ("nefes alamama", r"nefes\s+alama"),
    ("nefes almakta zorluk", r"nefes\s+almakta\s+zor"),
    ("göğüs ağrısı", r"göğ(üs|s\w*)\s+ağr"),
    ("göğüs sıkışması", r"göğ(üs|s\w*)\s+sıkış"),
    ("bilinç kaybı", r"bilinç\s+kayb|bilincini\s+kayb"),
    ("bilinç bulanıklığı", r"bilinç\s+bulanık|bilinci\s+bulan"),
    ("bayılma", r"bayıl"),
    ("yüksek ateş", r"yüksek\s+ateş|ateş\w*\s+" + _FEVER + r"(?!\d)|(?<!\d)" + _FEVER
     + r"\s*(°|derece)\s*(c\s+)?ateş"),
    ("kanama", r"kanam"),
    ("kan kusma", r"kan\s+kus"),
    ("kanlı balgam", r"kanlı\s+balgam"),
    ("siyah dışkı", r"siyah\s+(renkli\s+)?dışkı"),
    ("şiddetli baş ağrısı", r"şiddetli\s+baş\s+ağr"),
    ("felç", r"felç|felc"),
    ("konuşma bozukluğu", r"konuşma\s+bozuk|konuşmada\s+bozul"),
    ("güçsüzlük", r"güçsüz"),
    ("çarpıntı", r"çarpıntı"),
]

_COMPILED = [(label, re.compile(pattern)) for label, pattern in RED_FLAGS]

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
}


def display_label(label: str) -> str:
    """'shortness of breath (nefes darlığı)'; in the Turkish interface just the Turkish words."""
    import i18n
    if i18n.LANG == "tr":
        return label
    return f"{i18n.t(LABELS_EN.get(label, label))} ({label})"


def find_red_flags(text: str) -> list[str]:
    """Return red-flag labels found in text, in a fixed order, without duplicates."""
    if not text:
        return []
    low = tr_lower(text)
    return [label for label, rx in _COMPILED if rx.search(low)]
