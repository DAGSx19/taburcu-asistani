# 💊 Taburcu Asistanı

Doktorun yazdığı taburcu özetini, hastanın anlayacağı sade bir ilaç planına ve takvim dosyasına (.ics) çeviren küçük bir yarışma prototipi.

> **Bu uygulama tıbbi tavsiye değildir. Kararlarınızı doktorunuzla birlikte verin.**
>
> Arayüz İngilizcedir ("This app is not medical advice. Make your decisions together with your doctor."). Uygulamanın okuduğu taburcu özetleri ve örnek metinler Türkçedir; ayrıştırma kuralları da Türkçe metne göredir.

- Tıbbi tanı koymaz, yeni tıbbi bilgi eklemez; yalnızca girilen metni yorumlar.
- Metinde net olmayan doz, sıklık veya süreyi **tahmin etmez**; sarı uyarı gösterir.
- **Saat üretmez:** "günde 2 kez" gibi bir sıklıktan saat çıkarmaz. Saat yalnızca metinde yazıyorsa (`08:00`, `saat 9'da`), tek bir vakit yazıyorsa (`akşamları` → 21:00) ya da 24'ü tam bölen bir aralık yazıyorsa (`8 saatte bir` → 08:00'den başlayarak) gösterilir. Saati olmayan ilacın saatini kullanıcı kendisi yazabilir.
- **Satır atlamaz:** okuyamadığı her satırı, nedeniyle birlikte "These lines could not be read" bölümünde gösterir. Aynı satırda birden fazla ilaç varsa o satırı plana eklemez, bu bölümde gösterir.
- Tamamen yerel çalışır: dış API, internet, kullanıcı girişi, veritabanı yok.
- Girilen metin diske kaydedilmez ve loglanmaz (yalnızca açık tarayıcı oturumunun belleğinde tutulur). Streamlit kullanım istatistikleri `.streamlit/config.toml` ile kapalıdır.

## Kurulum (yaklaşık 2 dakika)

Python 3.10 veya üstü gerekir.

```bash
cd taburcu-asistani
python -m venv .venv
# macOS / Linux:
source .venv/bin/activate
# Windows:
.venv\Scripts\activate

pip install -r requirements.txt
```

Bağımlılıklar yalnızca `streamlit` ve `pytest`.

## Çalıştırma

```bash
streamlit run app.py
```

Tarayıcı açılmazsa http://localhost:8501 adresine gidin.

## Testler

```bash
pytest
```

## Sayfalar

Üst menüden (telefonda sayfanın üstündeki düğmelerden) sayfalar arasında geçilir:

| Sayfa | Ne işe yarar |
|---|---|
| 📝 Enter summary | Taburcu özetini yapıştırın ya da örnek seçin, başlama tarihini seçin, **Create plan**'a basın. Okunamayan satırlar planın altında listelenir. |
| ☀️ Today | İlaç kutusu gibi dört bölme: Morning, Midday, Evening, Night. Sıradaki ilaç büyük gösterilir, her doz için **Taken** işareti vardır. Kaç gün kullanılacağı yazmayan ilaçlar **Duration unclear** etiketiyle gösterilir. Altta önümüzdeki 7 günün gün gün planı vardır. |
| 💊 My medicines | Her ilaç için doz, sıklık, saatler, hangi günler, süre, yemekle ilişkisi ve özetteki asıl satır. Net olmayan bilgiler sarıyla işaretlidir. Saat, gün sayısı ve haftanın hangi günleri buradan değiştirilir. Özette olmayan bir ilaç **Add a medicine** bölümünden elle eklenebilir ("Medicine added by you" olarak gösterilir). |
| ⏰ Reminders | Takvim dosyası (.ics) indirir. Takvime girecek her ilaç kaynak satırıyla listelenir; **I have checked the information** işaretlenmeden indirme düğmesi açılmaz. Plan, saatler ya da ilaçlar değişince onay sıfırlanır. Saati, gün sayısı belli olmayan ilaçlar ve 24'ü tam bölmeyen aralıklar (ör. 5 saatte bir) takvime eklenmez, nedeni yazılır. "2 hafta sonra" gibi göreli kontrol tarihleri takvime eklenmez, uyarı gösterilir. |
| 🚨 Emergency | Özette listedeki belirti kelimeleri varsa 112 uyarısı; belirtiler "chest pain (göğüs ağrısı)" gibi İngilizce ve Türkçe gösterilir. Yoksa "None of the listed warning-sign words were found in this text. This is not a guarantee." yazar; 112 uyarısı ve **Call 112** düğmesi her zaman görünür. Yakınlarınızın numaralarını ekleyip tek dokunuşla arayabilirsiniz. |

Planlar, elle eklenen ilaçlar, "Taken" işaretleri ve yakın numaraları yalnızca tarayıcı açıkken bellekte durur; hiçbir yere kaydedilmez, sayfa yenilenince silinir.

Erişilebilirlik: düşük görenler için tasarlanmış **Atkinson Hyperlegible Next** yazı tipi uygulamayla birlikte gelir (`static/`, SIL OFL lisansı; internet gerekmez). Üstteki **Large text** düğmesi tüm yazıları büyütür. Renkler yüksek kontrastlıdır ve her vakit (sabah, öğle, akşam, gece) her sayfada aynı renkle gösterilir.

## Demo adımları (3 örnek metin)

1. **Sample 1: Normal discharge summary**
   - **Enter summary** sayfasında örneği seçin, **Create plan**'a basın. "Your plan is ready: 4 medicine(s) found" yazar. Başlık, hasta ve tanı gibi ilaç olmayan satırlar "These lines could not be read" bölümünde görünür.
   - **Today** sayfasında ilaçlar vakitlere göre dizilir. Augmentin ve Metformin'in saatleri metinde yazılı; Pantoprazol'de "sabah" → 09:00; Parol `6 saatte bir` → 08:00, 14:00, 20:00, 02:00. Bir dozu **Taken** diye işaretleyin, ilerleme çubuğu dolar.
   - **My medicines** sayfasında bir ilacın saatini değiştirin (ör. `07:30, 19:30`). Today sayfası hemen güncellenir.
   - **Reminders** sayfasında listeyi kontrol edin, **I have checked the information**'ı işaretleyin, "10 minutes before"u seçip **Download calendar**'a basın. Kontrol tarihi (Dec 15, 2026) de tüm gün etkinliği olarak eklenir.
2. **Sample 2: Dose / frequency unclear**
   - My medicines sayfasında sarı kutu: "This information is not clear in the text. Ask your doctor or pharmacist." Hangi bilginin net olmadığı ilaç ilaç yazılır.
   - Ramipril'in sıklığı yazmadığı için, Lasix'te "sabah-akşam" yazıp saat yazmadığı için saat **üretilmez**. Coumadin'de "yarım ya da 1 tablet" yazdığı için doz **tahmin edilmez**; süresi yazmadığı için Today sayfasında **Duration unclear** etiketi taşır.
   - Reminders sayfası, saati ya da süresi belli olmayan ilaçları takvime eklemediğini söyler. Kontrol "2 hafta sonra" yazdığı için "The follow-up date was not added to the calendar. Ask your doctor for the date." uyarısı çıkar.
3. **Sample 3: Contains red flags**
   - Kırmızı kutu: "If you have any of these symptoms, call 112 immediately or go to the nearest emergency department." Diğer sayfalarda da üstte kırmızı şerit görünür. **Emergency** sayfasında 112 düğmesi vardır.

Boş metinle ya da tanınmayan bir metinle **Create plan**'a basarsanız uygulama çökmez, ne yapılması gerektiğini söyler.

## Nasıl çalışır?

| Dosya | Görevi |
|---|---|
| `app.py` | Giriş noktası: sayfa menüsü, üst ve alt uyarı, Büyük yazı düğmesi |
| `views/` | Sayfalar: `ozet.py`, `bugun.py`, `ilaclar.py`, `hatirlatici.py`, `acil.py` |
| `ui.py` | Ortak görünüm (CSS), sayfa değişse de kaybolmayan oturum bilgisi, yardımcılar |
| `parser.py` | Her satırda birim (`mg`, `ml`, `tablet`, `kapsül`, `puf`...), `günde X kez`, `X saatte bir`, `3x1`, `sabah-akşam`, `X gün / hafta`, yemek ilişkisi (`tok`, `aç`, `yemekten sonra`, `yemekle`) ve kontrol tarihini düzenli ifadelerle arar. İlaç adı, doz ifadesinden hemen önceki kelimedir (`tablet`, `inhaler` gibi form kelimeleri atlanır). Bulunamayan alan `None` kalır ve `unclear_fields` listesine eklenir. |
| `schedule.py` | Saat üretmez, yalnızca metinde yazanı saate çevirir: yazılı saatler, tek vakit (sabah 09:00, öğle 14:00, akşam 21:00, gece 22:00) ve 24'ü tam bölen aralıklar (1, 2, 3, 4, 6, 8, 12 saat; 08:00'den başlayarak). 5, 7 gibi aralıklar için saat vermez. Saatleri vakit bölmelerine ayırır. |
| `redflags.py` | Türkçe büyük/küçük harfi doğru işleyerek (İ→i, I→ı) kırmızı bayrak ifadelerini arar. |
| `ics_export.py` | RFC 5545 uyumlu takvim (Europe/Istanbul, CRLF, 75 bayt satır katlama, metin kaçışları). Her doz saati için günlük tekrar eden etkinlik ve hatırlatıcı. |
| `.streamlit/config.toml` | Renk teması ve yazı tipi; kullanım istatistiği ve ilk açılıştaki e-posta sorusu kapalı; yalnızca bu bilgisayarda açılır. |
| `samples/` | 3 uydurma Türkçe taburcu özeti |
| `tests/` | pytest testleri (ayrıştırma, saatler, kırmızı bayrak, .ics, tüm sayfalar) |

### Bilinçli güvenlik kuralları

- Aynı satırda çelişen sıklıklar (ör. `2x1` ve `günde 3 kez`) varsa sıklık net değil sayılır.
- `ya da`, `veya`, `1-2 tablet` gibi belirsiz doz ifadelerinde doz boş bırakılır.
- `mg/dl`, `mmHg` gibi laboratuvar değerleri ilaç sanılmaz.
- Sıklıktan saat üretilmez; 24'ü tam bölmeyen aralıklar (5, 7 saat...) takvime aktarılmaz.
- Aynı satırda birden fazla ilaç varsa o satır plana eklenmez, okunamayan satırlar arasında gösterilir.
- Takvim, kullanıcı "I have checked the information" kutusunu işaretlemeden indirilemez.
- `3 ay` gibi ay cinsinden süreler gün sayısına çevrilmez (aylar farklı uzunlukta); takvim için kullanıcı gün sayısını kendisi girer.

## Bilinen sınırlar

- Kural tabanlıdır; her ilacın ayrı satırda olması beklenir. Birden fazla ilaçlı satır tespiti, ikinci doz ifadesinden önceki kelimeye bakar; bu kelime küçük bir yasak listesindeyse (ör. "ve", "sabah") gözden kaçabilir.
- Metinde saat çoğu zaman yazmadığı için birçok ilaç saatsiz kalır; saati kullanıcının yazması gerekir.
- Haftanın günleri seçildiğinde, gece yarısını geçen dozlar (ör. "8 saatte bir" → 00:00) Today sayfasında ve takvimde bir gün kayabilir.
- İlaç adı doz ifadesinden önce yazılmalıdır (`500 mg Parol` biçiminde ad bulunamaz ve uyarı verilir).
- İçinde "kontrol" geçen satırlar ilaç olarak değil, kontrol bilgisi olarak okunur.
- Kırmızı bayrak kontrolü anahtar kelimeye dayanır; olumsuz cümleleri ("göğüs ağrısı yok") ayırt etmez, bu yüzden temkinli tarafta kalır.
