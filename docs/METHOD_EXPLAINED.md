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
- **`has_multiple_drugs(line)`**: Bir satırda iki ilaç var gibi görünüyorsa (iki doz arasında yeni bir isim varsa) `True` döner. "Diovan 160 mg / Concor 5 mg" gibi eğik çizgili satırları da yakalar. O satır plana **eklenmez**, okunamayanlar listesine gider.
- **Sonradan eklenen kurallar (`tests/test_fixes.py`'de her birinin testi var):**
  - **`CONDITION_RE`**: "ağrı olursa", "olduğunda", "gerekirse" geçen ilaç "gerektiğinde" sayılır. Yazan "günde 3 kez" o zaman en fazla sayıdır, program değildir.
  - **`NOT_DAILY_RE`**: "haftada", "gün aşırı", "hafta içi" geçen ilacın sıklığı "net değil" olur. Haftalık bir ilaç asla her gün gibi gösterilmez.
  - **`ONCE_RE`**: "günde bir", "günde tek doz" ve "günde 1 tablet" günde 1 kez sayılır. "Günde 2 tablet" sayılmaz, çünkü 2 tablet bir arada da olabilir.
  - **Yemek kalıpları**: "yemeklerden sonra/önce", "öğle yemeğinden sonra", "yemeklerin ardından", "kahvaltıdan yarım saat önce" ve "kahvaltıda" okunur.
  - **Gece yatarken**: "akşam yatarken" tek seferdir.
  - **İsim**: "1 g" ve "nebül" gibi birim ve form kelimeleri atlanır. Krem ve jel gibi miktarı yazılmayan ilaçlar da okunur; dozları "net değil" olur.
  - **`_different_amounts(doses)`**: Aynı birim farklı miktarlarla geçiyorsa doz "net değil" olur. Örnekler: "sabah 2 tablet, akşam 1 tablet" ve "24 ünite sabah, 12 ünite akşam". Böylece hangi dozun ne zaman alınacağı karışmaz. "5 mg, 1 tablet" gibi güç ve adet birlikte yazılırsa sorun yok.
  - **`COUNT_UNITS` ve `MAX_COUNT`**: "Kreon 25000 kapsül" gibi bir adet biriminin önündeki 20'den büyük sayı dozun gücüdür, adet değildir. Doz olarak alınmaz.
  - **Süre**: "5 gün sonra 20 mg" gibi doz yolda değişiyorsa süre "net değil" olur.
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

- **`find_red_flags(text)`**: Metinde 25 uyarı ifadesini arar. Örnekler: "göğüs ağrısı", "nefes darlığı", "bayılma", "kanama", "idrarda kan", "bacakta şişlik", "yüzde kayma". Kelime köklerini ve ekleri kullandığı için "göğsünüzde sıkışma" ve "nefesiniz daralırsa" da bulunur.
- **`red_flag_mentions(text)`**: İki liste döner: bulunan uyarılar ve "kenara ayrılanlar". Kenara ayrılanlar, sadece olmadığı ya da geçmişte kaldığı söylenenlerdir.
- **`_is_negated(sentence)`**: Temkinli olumsuzluk kuralı. Bir cümle iki koşul birlikte sağlanırsa kenara ayrılır:
  1. cümlede "yok", "yoktu", "olmadı", "saptanmadı", "geriledi", "başvuran" veya "öyküsü" gibi bir işaret var;
  2. cümlede **hiçbir talimat yok**: "acil", "112", "başvurun", "olursa" ya da "-sa/-se" ile biten bir koşul.

  Emin değilse uyarı kalır. Kenara ayrılanlar da ekranda "bunlardan biri şimdi varsa 112'yi arayın" notuyla gösterilir.
- **`tr_lower(text)`**: Türkçeye uygun küçük harf yapar (I → ı, İ → i).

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
- **4 set var:**
  - **dev**: geliştirirken yazıldı.
  - **heldout (v1)**, **heldout_v2** ve **heldout_v3**: Her biri, ölçtüğü düzeltme turundan **önce** yazıldı ve GitHub'a kaydedildi (v2: commit e7e9901, v3: commit 700c75a). Sonra kurallar o seti görmeden çalıştırıldı. Hatalarına ancak ondan sonra baktık; bu yüzden bir kez kullanılan set artık "görülmüş" sayılır.
- **Ana sayılar (en yeni set v3, 2. tur düzeltmelerden önce → sonra; 2. tur v3'e bakılmadan yapıldı):**
  - 100 ilaç satırında güvensiz hata: 20 → 15
  - uydurulan değer: 29 boş alanın 3'ü → 1'i
  - alan doğruluğu: %84 → %86
  - kaçırılan acil işaret (işaret içeren her 100 metinde): 62,5 → 50
  - yanlış alarm: 0
- **Son düzeltmelerden sonra** tüm setlerde güvensiz hata 0, uydurulan değer 0 ve duyarlılık %100. Ama bu **iyimser**, çünkü kurallar tam bu hatalara bakılarak düzeltildi.
- **Dürüst özet:** Görmediği yeni yazım biçimlerinde uygulama 100 ilaç satırının yaklaşık 13–23'ünü yanlış okuyor ve yeni kelimelerle yazılan acil işaretlerin yaklaşık yarısını kaçırıyor.

## Jüri sorarsa: kısa cevaplar

- **"Neden yapay zekâ modeli değil de kurallar?"** Kurallar şeffaf, her kararın sebebi gösterilebilir ve internet gerekmez. Bedeli şu: yeni yazım biçimlerinde hata yapıyor. Bunu ölçtük ve README'de yazdık.
- **"Videoda 'asla tahmin etmez' diyorsunuz, doğru mu?"** Bu bir tasarım kuralı. Ölçünce görmediği metinde birkaç değerin yine doldurulduğunu bulduk (en yeni sette 29 boş alanın 1'i). Bunları raporladık ve düzelttik. Her ilacın yanında kaynak satır gösteriliyor, hasta kontrol edebiliyor.
- **"Neden üç held-out set?"** Bir setin hatalarına bakıp kural düzeltince o set artık tarafsız değildir. Her yeni seti, düzeltmelerden önce yazıp kaydettik. Commit tarihleri bunu gösteriyor.
- **"Olumsuzluğu nasıl yakalıyorsunuz?"** Aynı cümlede "yok" veya "olmadı" gibi bir işaret olmalı ve talimat olmamalı. "Göğüs ağrısı yoksa bile nefes darlığı olursa acile gelin" cümlesinde talimat olduğu için uyarı kalır. Bilerek temkinli: gerçek bir uyarıyı gizlemek, fazladan bir uyarıdan daha kötü.
- **"En büyük zayıflık ne?"** Yeni kelimelerle yazılan acil işaretler. En yeni sette sekiz işaretin dördü kaçtı. Kural tabanlı bir sistem, listesinde olmayanı bulamaz. Bu yüzden acil numarası her sayfada, her zaman gösteriliyor.
- **"Hasta verisi nerede saklanıyor?"** Hiçbir yerde. Metin sadece açık tarayıcı oturumunda duruyor.
