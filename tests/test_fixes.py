"""One test per rule fixed after the first held-out evaluation (see README, Evaluation)."""
from parser import parse_discharge, parse_line
from redflags import find_red_flags, red_flag_mentions


def test_food_meal_plural_and_possessive_forms():
    assert parse_line("Majezik 100 mg 2x1 yemeklerden sonra 7 gün").food == "Yemekten sonra"
    assert parse_line("Coraspin 100 mg 1x1 öğle yemeğinden sonra").food == "Yemekten sonra"
    assert parse_line("Novorapid 8 ünite yemeklerden önce günde 3 kez").food == "Yemekten önce"
    assert parse_line("Euthyrox 75 mcg her sabah kahvaltıdan yarım saat önce").food == "Yemekten önce"
    assert parse_line("Diamicron 60 mg sabah kahvaltıda").food == "Yemekle birlikte"
    assert parse_line("Metformin 1000 mg yemeklerle").food == "Yemekle birlikte"


def test_food_still_unclear_when_contradictory():
    med = parse_line("Parol 500 mg aç karnına yemekten sonra")
    assert med.food is None and "food" in med.unclear_fields


def test_condition_makes_it_as_needed_not_a_schedule():
    for line in ["Arveles 25 mg ağrı olduğunda en fazla günde 3 kez",
                 "Duphalac 1 ölçek günde 2 kez, kabızlık olursa",
                 "Voltaren 75 mg ampul gerekirse"]:
        med = parse_line(line)
        assert med.as_needed and med.frequency is None, line


def test_bedtime_in_the_evening_is_one_time():
    med = parse_line("Tamsulosin 0,4 mg kapsül akşam yatarken, sürekli")
    assert med.frequency == 1
    assert parse_line("Parol 500 mg sabah akşam gece").frequency == 3


def test_once_a_day_phrasings():
    assert parse_line("Ecopirin 100 mg günde bir, sürekli").frequency == 1
    assert parse_line("Rocephin 1 g günde tek doz, 3 gün").frequency == 1
    assert parse_line("Arcoxia 90 mg günde 1 tablet, 8 gün").frequency == 1
    assert parse_line("Glifor 850 mg günde 2 tablet").frequency is None  # two at once, or twice? not guessed


def test_name_skips_unit_and_form_words():
    assert parse_line("Augmentin BID 1 g 2x1 tok karnına 10 gün").name == "Augmentin"
    assert parse_line("Ventolin nebül 2,5 mg günde 3 kez").name == "Ventolin"


def test_gram_is_a_dose_but_gun_is_not():
    assert parse_line("Seftriakson 1 g günde 1 kez, 5 gün").dose == "1 g"
    assert parse_line("Parol 500 mg 10 gün").dose == "500 mg"


def test_cream_without_amount_is_a_medicine_with_unclear_dose():
    med = parse_line("Fucidin krem günde 2 kez yaraya, 7 gün")
    assert med.name == "Fucidin" and med.dose is None and med.frequency == 2 and med.duration_days == 7


def test_two_medicines_joined_with_a_slash_stay_out_of_the_plan():
    result = parse_discharge("Diovan 160 mg / Concor 5 mg sabah")
    assert not result.medications and result.unreadable_lines
    assert parse_discharge("Glukoz 180 mg/dl idi.").other_lines


def test_red_flag_synonyms_and_inflections():
    cases = {
        "Nefesiniz daralırsa acile başvurun.": "nefes darlığı",
        "Nefes almakta güçlük çekerseniz 112'yi arayın.": "nefes almakta zorluk",
        "Bilincinizde bulanıklık olursa acile gelin.": "bilinç bulanıklığı",
        "Dışkınızın rengi siyahlaşırsa acile başvurunuz.": "siyah dışkı",
        "İdrarda kan görürseniz acile başvurunuz.": "idrarda kan",
        "İdrar yapamazsanız acile gelin.": "idrar yapamama",
        "Bacağınızda ağrılı şişlik olursa acile başvurun.": "bacakta şişlik",
        "Yüzde kayma olursa 112'yi arayın.": "yüzde kayma",
        "Ani görme kaybı olursa 112'yi arayın.": "görme kaybı",
        "Şiddetli karın ağrısı olursa acile başvurun.": "şiddetli karın ağrısı",
    }
    for text, label in cases.items():
        assert label in find_red_flags(text), text


def test_negated_or_past_mentions_are_set_aside():
    for text in ["Hastanın göğüs ağrısı yoktu.", "Kanama bulgusu saptanmadı.", "Bayılma öyküsü yok.",
                 "Nefes darlığı şikayeti geriledi.", "Çarpıntı şikayeti ile başvuran hasta tedavi edildi."]:
        found, set_aside = red_flag_mentions(text)
        assert found == [] and set_aside, text


def test_negation_is_conservative():
    # An instruction in the same sentence keeps the warning, even with a negation word.
    assert "göğüs ağrısı" in find_red_flags("Göğüs ağrısı yok ise de tekrar olursa acile gelin.")
    assert "nefes darlığı" in find_red_flags("Göğüs ağrısı yoksa bile nefes darlığı olursa acile gelin.")
    # A real warning elsewhere in the text is not hidden by a negated mention.
    found, set_aside = red_flag_mentions("Yatışta göğüs ağrısı olmadı. Göğüs ağrısı olursa 112'yi arayın.")
    assert found == ["göğüs ağrısı"] and set_aside == []
    # No negation word: still a warning (keyword check, errs on the side of caution).
    assert find_red_flags("Kanama ve pıhtılaşma testleri normal.") == ["kanama"]


def test_weekly_and_every_other_day_are_never_shown_as_daily():
    for line in ["Alendronat 70 mg haftada bir sabah aç karnına", "Metotreksat 15 mg haftada 1 kez",
                 "Kolşisin 0,5 mg gün aşırı", "Digoksin 0,25 mg hafta içi günde 1 kez"]:
        med = parse_line(line)
        assert med.frequency is None and med.time_hint is None and "frequency" in med.unclear_fields, line


# Second round, after held-out v2.

def test_different_amounts_at_different_times_leave_the_dose_unclear():
    for line in ["Insuman Basal 24 ünite sabah, 12 ünite akşam", "Deltacortril 5 mg sabah 2 tablet akşam 1 tablet",
                 "Prednol 32 mg sabah, 3 gün sonra 16 mg"]:
        med = parse_line(line)
        assert med.dose is None and "dose" in med.unclear_fields, line
    assert parse_line("Bisoprolol 5 mg sabahları 1 tablet").dose == "5 mg, 1 tablet"


def test_a_large_number_before_a_count_unit_is_not_a_dose():
    med = parse_line("Kreon 25000 kapsül her yemekte 1 adet")
    assert med.name == "Kreon" and med.dose is None


def test_midday_half_tablet_is_not_a_second_medicine():
    result = parse_discharge("Lasix 40 mg sabah 1 tablet, öğlen yarım tablet")
    assert result.medications and result.medications[0].dose is None


def test_meals_and_bedtime_are_not_counted_as_once_a_day():
    med = parse_line("Gaviscon 1 ölçek yemeklerden sonra ve yatarken")
    assert med.frequency is None and med.time_hint is None


def test_every_day_one_tablet_and_symptom_conditions():
    assert parse_line("Plavix 75 mg her gün 1 tablet, 12 ay").frequency == 1
    assert parse_line("Ventolin 2 puf nefes darlığında").as_needed


def test_medicine_line_mentioning_kontrol_is_still_a_medicine():
    result = parse_discharge("Medrol 16 mg 1x1 sabah tok karnına, kontrolde azaltılacak\nKontrol: 15.12.2026")
    assert [m.name for m in result.medications] == ["Medrol"] and result.control_text == "15.12.2026"


def test_a_date_line_is_not_medicine_like():
    assert parse_discharge("Taburculuk tarihi: 02.12.2026").other_lines


def test_more_red_flag_phrasings():
    assert "çarpıntı" in find_red_flags("Kalbiniz çok hızlı atarsa acile başvurunuz.")
    assert "kanama" in find_red_flags("Ameliyat yerinden kan gelirse acile gelin.")


# Third round, after held-out v3 (so v3's after-fix numbers are optimistic too).

def test_iu_unit_with_turkish_lowercase():
    assert parse_line("Vitamin D3 50000 IU haftada bir, 8 hafta").dose == "50000 IU"


def test_patch_and_bedtime_words():
    assert parse_line("Nitroderm bant 5 mg günde 1 kez sabah takılır").name == "Nitroderm"
    assert parse_discharge("Atarax 25 mg gece yatmadan 1 tablet, 10 gün").medications


def test_breakfast_and_dinner_is_twice_a_day_with_food():
    med = parse_line("Metformin 500 mg kahvaltı ve akşam yemeğiyle")
    assert med.frequency == 2 and med.food == "Yemekle birlikte"


def test_step_change_leaves_duration_unclear():
    med = parse_line("Prednizolon 40 mg sabah, 5 gün sonra 20 mg sabah, 5 gün")
    assert med.duration_days is None and med.dose is None


def test_in_case_of_symptom():
    assert parse_line("Dramamine 50 mg bulantı halinde").as_needed


def test_third_round_red_flags():
    for text, label in {"Nefes nefese kalırsanız acile başvurun.": "nefes darlığı",
                        "Konuşamaz hale gelirseniz 112 aranmalı.": "konuşma bozukluğu",
                        "Sol kolunuzda uyuşma olursa 112'yi arayın.": "güçsüzlük",
                        "Göğüste baskı olursa 112'yi arayın.": "göğüs sıkışması",
                        "Dışkıda kan görürseniz acile başvurun.": "dışkıda kan"}.items():
        assert label in find_red_flags(text), text
