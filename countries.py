"""Small built-in country table: emergency numbers and phone formats (no external data)."""
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Country:
    code: str
    name: str
    emergency: str            # main number to call
    also: str                 # other emergency numbers worth knowing, shown as text
    dial: str                 # international calling code, e.g. "+90"
    trunk: str                # national prefix dropped in international form ("0", "1" or "")
    nsn: tuple                # (min, max) digits of the national number without the prefix
    example: str              # sample number in local format (not a real person's number)


COUNTRIES = [
    Country("TR", "Türkiye", "112", "", "+90", "0", (10, 10), "0555 000 00 00"),
    Country("DE", "Germany", "112", "", "+49", "0", (6, 11), "0151 00000000"),
    Country("NL", "Netherlands", "112", "", "+31", "0", (9, 9), "06 00000000"),
    Country("FR", "France", "112", "15 (medical emergency, SAMU)", "+33", "0", (9, 9), "06 00 00 00 00"),
    Country("AT", "Austria", "112", "144 (ambulance)", "+43", "0", (6, 13), "0660 0000000"),
    Country("BE", "Belgium", "112", "", "+32", "0", (8, 9), "0470 00 00 00"),
    Country("GB", "United Kingdom", "999", "112", "+44", "0", (9, 10), "07700 900000"),
    Country("IE", "Ireland", "112", "999", "+353", "0", (7, 9), "085 000 0000"),
    Country("US", "United States", "911", "", "+1", "1", (10, 10), "(555) 000-0000"),
    Country("CA", "Canada", "911", "", "+1", "1", (10, 10), "(555) 000-0000"),
    Country("AU", "Australia", "000", "112 (from mobile phones)", "+61", "0", (9, 9), "0400 000 000"),
    Country("NZ", "New Zealand", "111", "", "+64", "0", (8, 10), "021 000 0000"),
    Country("JP", "Japan", "119", "", "+81", "0", (9, 10), "090-0000-0000"),
    Country("KR", "South Korea", "119", "", "+82", "0", (8, 10), "010-0000-0000"),
    Country("IN", "India", "112", "108 (ambulance in most states)", "+91", "0", (10, 10), "098000 00000"),
]
BY_CODE = {c.code: c for c in COUNTRIES}
DEFAULT = "TR"


def get(code: str) -> Country:
    return BY_CODE.get(code, BY_CODE[DEFAULT])


def normalize_phone(raw: str, country: Country):
    """Turn what the user typed into an international number for a tel: link.

    Returns (e164, error). Accepts local form ("0555 000 00 00") or full
    international form ("+90 555 000 00 00", "0090 ..."). Never guesses a country
    code for a number that is already international.
    """
    text = (raw or "").strip()
    if not text or not re.fullmatch(r"\+?[\d\s().\-/]+", text):
        return None, f"The phone number is not valid. Example for {country.name}: {country.example}"
    digits = re.sub(r"\D", "", text)
    if text.startswith("+") or digits.startswith("00"):
        digits = digits[2:] if digits.startswith("00") and not text.startswith("+") else digits
        if 7 <= len(digits) <= 15:
            return "+" + digits, None
        return None, "An international number must have 7 to 15 digits after the +."
    if country.trunk and digits.startswith(country.trunk) and len(digits) - 1 >= country.nsn[0]:
        digits = digits[len(country.trunk):]
    lo, hi = country.nsn
    if not (lo <= len(digits) <= hi):
        return None, f"The phone number is not valid. Example for {country.name}: {country.example}"
    return country.dial + digits, None


_MAPS = "https://www.google.com/maps/search/?"


def nearby_links(country: Country):
    """Map searches for the nearest hospital and pharmacy.

    Only a search phrase goes into the link; the app sends nothing itself. The map
    site, opened by the user, may ask for their location in the browser.
    """
    from urllib.parse import urlencode
    if country.code == "TR":
        phrases = ["en yakın hastane", "nöbetçi eczane"]
    else:
        phrases = ["hospital near me", "pharmacy near me"]
    labels = ["🏥 Nearest hospital", "💊 Nearest pharmacy" + (" on duty (nöbetçi)" if country.code == "TR" else "")]
    return [(label, _MAPS + urlencode({"api": "1", "query": q})) for label, q in zip(labels, phrases)]
