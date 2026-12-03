from countries import COUNTRIES, get, normalize_phone
from redflags import emergency_message


def test_known_emergency_numbers():
    assert get("TR").emergency == "112"
    assert get("US").emergency == "911"
    assert get("GB").emergency == "999"
    assert get("AU").emergency == "000"
    assert get("XX").code == "TR"  # unknown falls back to the default
    assert len({c.code for c in COUNTRIES}) == len(COUNTRIES)


def test_local_numbers_become_international():
    assert normalize_phone("0555 000 00 00", get("TR")) == ("+905550000000", None)
    assert normalize_phone("555 000 00 00", get("TR")) == ("+905550000000", None)
    assert normalize_phone("(555) 000-0000", get("US")) == ("+15550000000", None)
    assert normalize_phone("1 555 000 0000", get("US")) == ("+15550000000", None)
    assert normalize_phone("07700 900000", get("GB")) == ("+447700900000", None)


def test_international_input_is_kept():
    assert normalize_phone("+49 151 00000000", get("TR")) == ("+4915100000000", None)
    assert normalize_phone("0049 151 00000000", get("TR")) == ("+4915100000000", None)


def test_bad_numbers_are_rejected_with_country_example():
    e164, err = normalize_phone("abc", get("FR"))
    assert e164 is None and "France" in err
    e164, err = normalize_phone("0555 000", get("TR"))
    assert e164 is None and "0555 000 00 00" in err


def test_emergency_message_uses_country_number():
    assert "call 911 immediately" in emergency_message("911")
    assert "call 112 immediately" in emergency_message("112")
