# Yöntem: her dosya ve önemli fonksiyon ne yapar?

Jüri "bu fonksiyon ne yapıyor?" diye sorarsa diye kısa ve sade açıklamalar. Uygulama **kural tabanlı**: yapay zekâ modeli, dış API, internet, giriş ya da veritabanı yok. Her şey düzenli ifadelerle (regex) ve basit Python koduyla yapılıyor.

## Tek cümlede

Taburcu özetini satır satır okur. Her satırda ilaç adı, doz, sıklık, süre ve yemekle ilişkiyi arar. Metinde olmayan bir bilgiyi **asla tahmin etmez**, onu sarı renkle "net değil, doktorunuza sorun" diye gösterir. Sonucu bir ilaç kutusu görünümüne, takvim dosyasına, yazdırılabilir tabloya ve acil durum sayfasına çevirir.

## parser.py: metni okuyan kısım (en önemlisi)

- **`parse_discharge(text)`**: Bütün özeti alır ve her boş olmayan satırı 4 yerden birine koyar:
  1. ilaç (`medications`),
  2. kontrol tarihi (`control_date`),
  3. "okunamadı" listesi, sebebiyle birlikte (`unreadable_lines`),
  4. diğer satırlar, yani başlıklar ve hikâye kısmı (`other_lines`).

  Böylece hiçbir satır sessizce kaybolmaz. İçinde "kontrol" geçen satırı kontrol tarihi olarak okur.
- **`parse_line(line)`**: Tek bir satırdan bir `Medication` (ilaç) nesnesi çıkarır. Önce bir "çapa" arar: doz (`500 mg`), `2x1` ya da `tablet` gibi bir kelime. Çapa yoksa satır ilaç sayılmaz. Sonra şu fonksiyonları sırayla çağırır:
  - **`_extract_name`**: İlaç adı, dozdan hemen önceki kelimedir. `tablet` ve `inhaler` gibi form kelimelerini atlar. Önceki kelime "günde", "sabah" gibi bir kelimeyse adı boş bırakır, yani tahmin etmez.
  - **`_extract_frequency`**: Günde kaç kez alınacağını bulur:
    - `günde 2 kez`, `2x1`, `8 saatte bir`, `sabah-akşam`, `gerektiğinde`;
    - iki işaret birbiriyle çelişirse, örneğin `günde 3 kez` ile `sabah-akşam`, sıklığı "net değil" yapar;
    - tek bir zaman kelimesi varsa saat ipucu koyar ("akşam" → 21:00).
  - **`_extract_explicit_times`**: Metinde yazan saatleri alır (`08:00`, `saat 9'da`).
  - **`_extract_duration`**: `7 gün`, `2 hafta`, `3 ay` ya da `sürekli` bilgisini alır. Ay uzunlukları farklı olduğu için ayı güne çevirmez.
  - **`_extract_food`**: Aç karnına, tok karnına, yemekten önce/sonra, yemekle. Çelişen ifade varsa "net değil" der.
- **`has_multiple_drugs(line)`**: Bir satırda iki ilaç var gibi görünüyorsa (iki doz arasında yeni bir isim varsa) `True` döner. O satır plana **eklenmez**, okunamayanlar listesine gider.
- **`looks_like_medicine(line)`**: Okunamayan bir satırın yine de ilaçla ilgili olup olmadığına bakar. Öyleyse kullanıcıya "bu satır okunamadı" diye gösterilir.
- **`DOSE_RE`, `X_RE`, `FREQ_RE`...**: Bu kalıpları bulan düzenli ifadeler. `mg/dl` gibi laboratuvar birimlerini doz saymaz.

## schedule.py: saatler

- **`build_times(med)`**: Saati sadece metinden alır, uydurmaz. Saat şu sırayla aranır:
  1. yazılı saat;
  2. 24'ü tam bölen aralık (`8 saatte bir` → 08:00, 16:00, 00:00);
  3. tek zaman kelimesi.

  "Günde 2 kez" yazıp saat yazmayan bir ilaç için `None` döner ve kullanıcı saati kendisi girer.
- **`times_for_interval(hours)`**: Aralıktan saat üretir. 5 ya da 7 saat gibi 24'ü bölmeyen aralıklarda saat vermez, çünkü saatler her gün kayardı.
- **`slot_for_time(t)`**: Saati sabah, öğle, akşam ya da gece bölmesine koyar (ilaç kutusu görünümü için).
- **`course_info(...)`**: Tedavinin kaçıncı gününde olunduğunu ve bitiş gününü hesaplar. Bunu sadece süre yazılıysa yapar.

## redflags.py: acil uyarı işaretleri

- **`find_red_flags(text)`**: Metinde "göğüs ağrısı", "nefes darlığı", "bayılma", "kanama" gibi 18 uyarı ifadesini arar. Kelime köklerini kullandığı için "göğsünüzde sıkışma" da bulunur.
- **`tr_lower(text)`**: Türkçeye uygun küçük harf yapar (I → ı, İ → i).
- **Sınırı:** Olumsuzluğu anlamaz. "Göğüs ağrısı yoktu" cümlesinde de uyarı verir. Bu bilerek seçildi: temkinli tarafta kalmak için.

## ics_export.py: takvim dosyası

- **`build_ics(...)`**: Telefon takvimine eklenecek `.ics` dosyasını yazar:
  - her doz saati için tekrar eden bir etkinlik ve hatırlatıcı;
  - kontrol günü için ayrı bir etkinlik.

  Standart kurallara (RFC 5545) uyar: satır katlama ve özel karakterler.
- Kullanıcı "Bilgileri kontrol ettim" kutusunu işaretlemeden dosya indirilemez (`views/hatirlatici.py`).

## share.py: yazdır ve paylaş

- **`doctor_questions(...)`**: Net olmayan her bilgi için doktora sorulacak bir soru yazar (örnek: "Ramipril'i günde kaç kez almalıyım?").
- **`printable_html(...)`**: Yazdırılabilir ilaç tablosunu oluşturur.
- **`plan_text(...)`**: Planı QR kodu ve sesli okuma için düz metne çevirir.
- **`diet_lines(...)`**: Özette yemek ve diyetle ilgili satırları bulur. Genel öneriler "tıbbi tavsiye değildir" etiketiyle ayrı gösterilir.

## Diğer dosyalar

- **`qr.py`**: Kendi yazdığımız küçük bir QR kod oluşturucu. Algoritması Project Nayuki'nin örneğini izliyor. Ekstra kütüphane gerekmesin diye yazdık.
- **`countries.py`**:
  - **`normalize_phone`**: Telefon numarasını `+90…` biçimine çevirir.
  - **`nearby_links`**: En yakın hastane ve eczane için harita arama linki yapar.
- **`i18n.py`, `i18n_data.py`**: Türkçe, İngilizce ve Almanca arayüz. **`t()`** bir metni seçili dile çevirir.
- **`ui.py`**: Ortak görünüm (CSS) ve sayfa değişince kaybolmayan oturum bilgisi (`bind`/`sync`).
- **`music.py`**: Rahatlatıcı müziği kodla üretir (WAV).
- **`views/`**: Altı sayfa: Özet gir, Bugün, İlaçlarım, Hatırlatıcı, Yazdır ve paylaş, Acil.

## Değerlendirme (eval/)

- **`eval/run_eval.py`**: Uygulamanın kendi ayrıştırıcısını ve uyarı kontrolünü, elle etiketlenmiş uydurma satırlarda çalıştırır.
- Her alanı 4 sonuçtan biriyle işaretler:
  - **doğru**;
  - **atlandı**: metinde var ama "net değil" dendi, bu güvenli bir hata;
  - **yanlış**: metindekinden farklı bir değer;
  - **uyduruldu**: metinde yok ama doldurulmuş.
- **Önemli sayılar (held-out set):**
  - 100 ilaç satırında 23,3 güvensiz hata;
  - uydurulan değer 0;
  - kaçırılan acil işaret: içinde işaret olan her 100 metinde 35,7.
- **Neden held-out?** Kurallar dondurulduktan sonra yazıldı ve sonuçlara bakıp kural değiştirilmedi. Böylece yeni yazım biçimlerinde ne olacağını dürüstçe gösterir.

## Jüri sorarsa: kısa cevaplar

- **"Neden yapay zekâ modeli değil de kurallar?"** Kurallar şeffaf, her kararın sebebi gösterilebilir, internet gerekmez ve en önemlisi değer uydurmaz. Değerlendirmede uydurulan değer 0 çıktı.
- **"En büyük zayıflık ne?"** Yeni yazım biçimleri. Örneğin "yemeklerden sonra" yanlışlıkla "yemekle" okunuyor ve olumsuz cümleler ("ağrı yoktu") uyarı veriyor. Bir ay daha olsa bunları düzeltip yeni bir test setiyle ölçerdik.
- **"Hasta verisi nerede saklanıyor?"** Hiçbir yerde. Metin sadece açık tarayıcı oturumunda duruyor.
