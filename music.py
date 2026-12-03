"""A gentle, loopable ambient pad made on the fly with the standard library.

No audio file is downloaded or bundled: the sound is synthesised from a few soft
sine tones whose volumes rise and fall slowly. All frequencies are whole numbers
and all volume cycles fit the length exactly, so the clip loops without a click.
"""
import array
import io
import math
import wave

# (frequency in Hz, how many slow swells per loop, phase); a soft C-major-7 colour
_VOICES = [(131, 1, 0.0), (165, 2, 1.3), (196, 1, 2.1), (247, 3, 0.7), (262, 2, 3.9), (330, 1, 5.0)]


def make_calm_wav(seconds: int = 48, rate: int = 16000, volume: float = 0.35) -> bytes:
    n = seconds * rate
    two_pi = 2 * math.pi
    samples = array.array("h", bytes(2 * n))
    voices = len(_VOICES)
    for freq, swells, phase in _VOICES:
        step = two_pi * freq / rate
        lfo_step = two_pi * swells / n
        for i in range(n):
            amp = 0.5 + 0.5 * math.sin(lfo_step * i + phase)
            samples[i] += int(volume * 32767 / voices * amp * amp * math.sin(step * i))
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.tobytes())
    return buf.getvalue()
