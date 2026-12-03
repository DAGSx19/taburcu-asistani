import pytest

from qr import encode, to_svg


def _finder_ok(m, x0, y0):
    for dy in range(7):
        for dx in range(7):
            ring = max(abs(dx - 3), abs(dy - 3))
            if m[y0 + dy][x0 + dx] != (ring != 2):
                return False
    return True


def test_qr_size_and_finder_patterns():
    m = encode("Hello")
    assert len(m) == 21 and all(len(r) == 21 for r in m)
    for x0, y0 in [(0, 0), (14, 0), (0, 14)]:
        assert _finder_ok(m, x0, y0)
    m = encode("x" * 300)
    assert (len(m) - 17) % 4 == 0 and len(m) > 21


def test_qr_svg():
    svg = to_svg(encode("Hi"))
    assert svg.startswith("<svg") and 'aria-label="QR code"' in svg


def test_qr_decodes_when_opencv_is_available():
    cv2 = pytest.importorskip("cv2")
    np = pytest.importorskip("numpy")
    text = "Parol 500 mg: 08:00, 14:00, 20:00\nAugmentin 1000 mg: 08:00, 20:00 (7 days)"
    m = encode(text)
    n, s = len(m), 8
    img = np.full(((n + 8) * s, (n + 8) * s), 255, np.uint8)
    for y in range(n):
        for x in range(n):
            if m[y][x]:
                img[(y + 4) * s:(y + 5) * s, (x + 4) * s:(x + 5) * s] = 0
    assert cv2.QRCodeDetector().detectAndDecode(img)[0] == text
