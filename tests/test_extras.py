"""Medicine name list, offline music, nearby-place links, sample translations."""
import io
import wave
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from countries import get, nearby_links
from medicines import FORMS, MEDICINE_NAMES
from music import make_calm_wav

ROOT = Path(__file__).resolve().parent.parent


def test_medicine_list_is_large_names_only():
    assert len(MEDICINE_NAMES) >= 150
    assert len(set(n.lower() for n in MEDICINE_NAMES)) == len(MEDICINE_NAMES)
    assert MEDICINE_NAMES == sorted(MEDICINE_NAMES, key=str.casefold)
    # names only: no doses, no instructions
    assert not any(ch.isdigit() for n in MEDICINE_NAMES for ch in n.replace("Devit-3", "").replace("B12", ""))
    for name in ["Parol", "Augmentin", "Metformin", "Coraspin", "Lasix"]:
        assert name in MEDICINE_NAMES
    assert "Tablet" in FORMS and "Syrup" in FORMS


def test_music_is_generated_offline_as_wav():
    data = make_calm_wav(seconds=4, rate=8000)
    with wave.open(io.BytesIO(data)) as w:
        assert w.getnchannels() == 1 and w.getframerate() == 8000
        assert w.getnframes() == 4 * 8000
        frames = w.readframes(w.getnframes())
    peak = max(abs(int.from_bytes(frames[i:i + 2], "little", signed=True)) for i in range(0, len(frames), 2))
    assert 1000 < peak < 32767 * 0.6  # audible but gentle, never clipping


def test_nearby_links_only_search_maps_no_personal_data():
    for code, words in [("TR", ["hastane", "nöbetçi eczane"]), ("US", ["hospital", "pharmacy"])]:
        links = nearby_links(get(code))
        assert len(links) == 2
        for (label, url), word in zip(links, words):
            u = urlparse(url)
            assert u.scheme == "https" and u.netloc == "www.google.com"
            q = parse_qs(u.query)
            assert set(q) == {"api", "query"} and word in q["query"][0]


def test_every_sample_has_an_english_translation():
    for f in (ROOT / "samples").glob("*.txt"):
        src = f.read_text(encoding="utf-8").splitlines()
        for lang in ("en", "de"):
            tr = ROOT / "samples" / lang / f.name
            assert tr.exists(), (lang, f.name)
            # line by line, so each original line can be shown with its translation
            assert len(tr.read_text(encoding="utf-8").splitlines()) == len(src), (lang, f.name)


def test_doctor_questions_cover_every_unclear_point():
    from parser import parse_discharge
    from share import doctor_questions
    r = parse_discharge((ROOT / "samples" / "2_doz_net_degil.txt").read_text(encoding="utf-8"))
    qs = doctor_questions(r.medications, r, r.unreadable_lines,
                          labels=lambda m: [] if m.as_needed else ["no time written in the text"],
                          irregular=lambda m: False)
    text = "\n".join(qs)
    assert "How much Coraspin" in text and "How many times a day should I take Ramipril" in text
    assert "exact date of my follow-up" in text


def test_diet_lines_only_from_text_and_speech_is_local():
    from share import diet_lines, speech_html
    assert diet_lines(["Tuzsuz diyet uygulayınız.", "Hasta: X"]) == ["Tuzsuz diyet uygulayınız."]
    h = speech_html("Merhaba", "tr-TR")
    assert "speechSynthesis" in h and "http" not in h
