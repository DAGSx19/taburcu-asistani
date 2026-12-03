from redflags import find_red_flags, tr_lower


def test_tr_lower():
    assert tr_lower("İSTANBUL IŞIK ÇÖĞÜŞ") == "istanbul ışık çöğüş"
    assert len(tr_lower("İİII")) == 4


def test_uppercase_turkish_flags():
    found = find_red_flags("ÇARPINTI, BİLİNÇ KAYBI ve GÖĞÜS AĞRISI olursa")
    assert found == ["göğüs ağrısı", "bilinç kaybı", "çarpıntı"]


def test_suffixes():
    text = "nefes darlığınız, yüksek ateşi, kanaması, yüz felci, konuşmada bozulma, güçsüzlüğü"
    assert set(find_red_flags(text)) == {
        "nefes darlığı", "yüksek ateş", "kanama", "felç", "konuşma bozukluğu", "güçsüzlük",
    }


def test_no_false_positive_on_normal_text():
    assert find_red_flags("Göğüs Hastalıkları polikliniğine kontrole geliniz.") == []
    assert find_red_flags("") == []


def test_extended_phrases_with_suffixes():
    cases = {
        "Göğsünde ağrı olursa": "göğüs ağrısı",
        "GÖĞSÜNDE SIKIŞMA hissederse": "göğüs sıkışması",
        "nefes alamama durumunda": "nefes alamama",
        "nefes almakta zorluk çekerse": "nefes almakta zorluk",
        "Nefes almakta zorlanırsa": "nefes almakta zorluk",
        "evde bayıldı": "bayılma",
        "BAYILMA olursa": "bayılma",
        "bilinç bulanıklığı": "bilinç bulanıklığı",
        "siyah dışkılama": "siyah dışkı",
        "siyah renkli dışkı": "siyah dışkı",
        "kan kusması": "kan kusma",
        "Kanlı balgam": "kanlı balgam",
        "ŞİDDETLİ BAŞ AĞRISI": "şiddetli baş ağrısı",
        "ateşi 39 olursa": "yüksek ateş",
        "ateş 38,5'in üzerinde": "yüksek ateş",
        "38 derece ateş": "yüksek ateş",
        "38,5 °C ateş": "yüksek ateş",
    }
    for text, label in cases.items():
        assert label in find_red_flags(text), text


def test_extended_list_no_false_positive():
    assert find_red_flags("Kan şekeri ölçümü yapın. Ateşi 36,8 idi. Baş ağrısı için Parol.") == []
    assert find_red_flags("Ateş 37 derece") == []
