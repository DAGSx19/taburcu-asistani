"""Translations of the interface: (English, Turkish, German).

English is the source text in the code. {} in the English text stands for a value;
{0}, {1}... in a translation place those values (so the word order can change).
Medical warnings are translated word for word, never softened.
"""

ENTRIES = [
    # --- app frame, navigation, settings ------------------------------------------------
    ("Discharge Assistant", "Taburcu Asistanı", "Entlassungs-Assistent"),
    ("Enter summary", "Özeti gir", "Bericht eingeben"),
    ("Today", "Bugün", "Heute"),
    ("My medicines", "İlaçlarım", "Meine Medikamente"),
    ("Reminders", "Hatırlatıcılar", "Erinnerungen"),
    ("Print & share", "Yazdır ve paylaş", "Drucken & teilen"),
    ("Emergency", "Acil durum", "Notfall"),
    ("Settings", "Ayarlar", "Einstellungen"),
    ("Large text", "Büyük yazı", "Große Schrift"),
    ("Country (sets the emergency number)", "Ülke (acil durum numarasını belirler)",
     "Land (bestimmt die Notrufnummer)"),
    ("Language", "Dil", "Sprache"),
    ("Automatic (from country)", "Otomatik (ülkeye göre)", "Automatisch (nach Land)"),
    ("Relaxing music", "Rahatlatıcı müzik", "Entspannende Musik"),
    ("A calm sound made by the app itself. Nothing is downloaded.",
     "Uygulamanın kendi ürettiği sakin bir ses. Hiçbir şey indirilmez.",
     "Ein ruhiger Klang, den die App selbst erzeugt. Nichts wird heruntergeladen."),
    ("Settings are kept only while this browser tab is open.",
     "Ayarlar yalnızca bu tarayıcı sekmesi açıkken saklanır.",
     "Die Einstellungen bleiben nur erhalten, solange dieser Browser-Tab geöffnet ist."),
    ("Emergency number in {}:", "{0} acil durum numarası:", "Notrufnummer in {0}:"),
    ("🚨 Your summary mentions emergency warning signs.", "🚨 Özetinizde acil durum uyarı belirtileri geçiyor.",
     "🚨 Ihr Bericht erwähnt Warnzeichen für einen Notfall."),
    ("See what to do", "Ne yapmalıyım?", "Was ist zu tun?"),
    ("This app is not medical advice. Make your decisions together with your doctor.",
     "Bu uygulama tıbbi tavsiye değildir. Kararlarınızı doktorunuzla birlikte verin.",
     "Diese App ist keine ärztliche Beratung. Entscheiden Sie gemeinsam mit Ihrem Arzt."),
    ("This information is not clear in the text. Ask your doctor or pharmacist.",
     "Bu bilgi metinde net değil. Doktorunuza veya eczacınıza sorun.",
     "Diese Information ist im Text nicht eindeutig. Fragen Sie Ihren Arzt oder Ihre Apotheke."),
    ("Follow the instructions your doctor wrote.", "Doktorunuzun yazdığı talimatlara uyun.",
     "Halten Sie sich an die Anweisungen, die Ihr Arzt geschrieben hat."),
    ("Not clear in the text", "Metinde net değil", "Im Text nicht eindeutig"),
    ("There is no plan yet. Enter your discharge summary first and your plan will appear here.",
     "Henüz bir plan yok. Önce taburcu özetinizi girin, planınız burada görünecek.",
     "Es gibt noch keinen Plan. Geben Sie zuerst Ihren Entlassungsbericht ein, dann erscheint Ihr Plan hier."),
    ("Enter my discharge summary", "Taburcu özetimi gir", "Meinen Entlassungsbericht eingeben"),
    ("🔊 Read aloud", "🔊 Sesli oku", "🔊 Vorlesen"),
    ("Stop", "Durdur", "Stopp"),

    # --- field labels, frequency, duration, food --------------------------------------
    ("medicine name", "ilacın adı", "Name des Medikaments"),
    ("dose", "doz", "Dosis"),
    ("how often to take it", "ne sıklıkla alınacağı", "wie oft es einzunehmen ist"),
    ("for how many days", "kaç gün kullanılacağı", "wie viele Tage"),
    ("relation to food", "yemekle ilişkisi", "Bezug zum Essen"),
    ("follow-up date", "kontrol tarihi", "Kontrolltermin"),
    ("no time written in the text", "metinde saat yazmıyor", "im Text steht keine Uhrzeit"),
    ("an interval of every {} hours cannot be shown on a calendar",
     "{0} saatte bir aralığı takvimde gösterilemez",
     "ein Abstand von {0} Stunden kann nicht im Kalender gezeigt werden"),
    ("This interval cannot be shown on a calendar. Ask your doctor or pharmacist.",
     "Bu aralık takvimde gösterilemez. Doktorunuza veya eczacınıza sorun.",
     "Dieser Abstand kann nicht im Kalender gezeigt werden. Fragen Sie Ihren Arzt oder Ihre Apotheke."),
    ("Ongoing", "Sürekli", "Dauerhaft"),
    ("Medicine with unclear name", "Adı net olmayan ilaç", "Medikament mit unklarem Namen"),
    ("Every {} hours", "{0} saatte bir", "Alle {0} Stunden"),
    ("As needed", "Gerektiğinde", "Bei Bedarf"),
    ("Set by you", "Sizin belirlediğiniz", "Von Ihnen festgelegt"),
    ("Once a day", "Günde 1 kez", "Einmal täglich"),
    ("{} times a day", "Günde {0} kez", "{0}-mal täglich"),
    ("1 day", "1 gün", "1 Tag"),
    ("{} days", "{0} gün", "{0} Tage"),
    ("1 week", "1 hafta", "1 Woche"),
    ("{} weeks", "{0} hafta", "{0} Wochen"),
    ("1 month", "1 ay", "1 Monat"),
    ("{} months", "{0} ay", "{0} Monate"),
    ("in {}", "{0} sonra", "in {0}"),
    ("in 1 day", "1 gün sonra", "in 1 Tag"),
    ("in {} days", "{0} gün sonra", "in {0} Tagen"),
    ("in 1 week", "1 hafta sonra", "in 1 Woche"),
    ("in {} weeks", "{0} hafta sonra", "in {0} Wochen"),
    ("in 1 month", "1 ay sonra", "in 1 Monat"),
    ("in {} months", "{0} ay sonra", "in {0} Monaten"),
    ("(until {})", "({0} tarihine kadar)", "(bis {0})"),
    ("After eating (on a full stomach)", "Tok karnına", "Nach dem Essen (mit vollem Magen)"),
    ("On an empty stomach", "Aç karnına", "Auf nüchternen Magen"),
    ("Before meals", "Yemekten önce", "Vor den Mahlzeiten"),
    ("After meals", "Yemekten sonra", "Nach den Mahlzeiten"),
    ("With meals", "Yemekle birlikte", "Zu den Mahlzeiten"),
    ("Not specified", "Belirtilmedi", "Nicht angegeben"),
    ("Morning", "Sabah", "Morgens"),
    ("Midday", "Öğle", "Mittags"),
    ("Evening", "Akşam", "Abends"),
    ("Night", "Gece", "Nachts"),
    ("'{}' is not a valid time (example: 08:00).", "'{0}' geçerli bir saat değil (örnek: 08:00).",
     "'{0}' ist keine gültige Uhrzeit (Beispiel: 08:00)."),
    ("Tablet", "Tablet", "Tablette"),
    ("Capsule", "Kapsül", "Kapsel"),
    ("Syrup", "Şurup", "Sirup"),
    ("Drops", "Damla", "Tropfen"),
    ("Inhaler (puffs)", "İnhaler (puf)", "Inhalator (Hübe)"),
    ("Injection", "İğne / enjeksiyon", "Spritze / Injektion"),
    ("Cream / ointment", "Krem / merhem", "Creme / Salbe"),
    ("Sachet", "Saşe", "Beutel"),
    ("Suppository", "Fitil", "Zäpfchen"),
    ("Liquid", "Sıvı", "Flüssigkeit"),
    ("Other", "Diğer", "Andere"),

    # --- parser reasons ----------------------------------------------------------------
    ("No medicine information recognised.", "İlaç bilgisi tanınamadı.", "Keine Medikamenten-Angabe erkannt."),
    ("This line seems to contain more than one medicine. To avoid misreading it, the line was not added to "
     "the plan; write each medicine on its own line.",
     "Bu satırda birden fazla ilaç var gibi görünüyor. Yanlış okumamak için satır plana eklenmedi; her ilacı ayrı "
     "bir satıra yazın.",
     "Diese Zeile scheint mehr als ein Medikament zu enthalten. Damit sie nicht falsch gelesen wird, wurde sie "
     "nicht in den Plan übernommen; schreiben Sie jedes Medikament in eine eigene Zeile."),
    ("No date found in the follow-up line.", "Kontrol satırında tarih bulunamadı.",
     "In der Kontroll-Zeile wurde kein Datum gefunden."),

    # --- Enter summary page ------------------------------------------------------------
    ("I will paste my own text", "Kendi metnimi yapıştıracağım", "Ich füge meinen eigenen Text ein"),
    ("Sample 1: Normal discharge summary", "Örnek 1: Normal taburcu özeti", "Beispiel 1: Normaler Entlassungsbericht"),
    ("Sample 2: Dose / frequency unclear", "Örnek 2: Doz / sıklık net değil", "Beispiel 2: Dosis / Häufigkeit unklar"),
    ("Sample 3: Contains red flags", "Örnek 3: Acil uyarı belirtileri içeriyor", "Beispiel 3: Enthält Warnzeichen"),
    ("Turn your discharge summary into a simple plan", "Taburcu özetinizi basit bir plana dönüştürün",
     "Ihr Entlassungsbericht als einfacher Plan"),
    ("Paste the discharge summary your doctor wrote (in Turkish) below. The app only reads this text: it adds "
     "no new information and never guesses an unclear dose. Your text is not saved anywhere.",
     "Doktorunuzun yazdığı taburcu özetini (Türkçe) aşağıya yapıştırın. Uygulama yalnızca bu metni okur: yeni "
     "bilgi eklemez ve net olmayan bir dozu asla tahmin etmez. Metniniz hiçbir yere kaydedilmez.",
     "Fügen Sie unten den Entlassungsbericht ein, den Ihr Arzt (auf Türkisch) geschrieben hat. "
     "Die App liest nur diesen Text: Sie fügt keine neuen Informationen hinzu und rät niemals eine unklare Dosis. "
     "Ihr Text wird nirgendwo gespeichert."),
    ("1. Paste the text", "1. Metni yapıştırın", "1. Text einfügen"),
    ("You can also choose a ready-made sample to try", "Denemek için hazır bir örnek de seçebilirsiniz",
     "Sie können auch ein fertiges Beispiel zum Ausprobieren wählen"),
    ("Discharge summary", "Taburcu özeti", "Entlassungsbericht"),
    ("2. Choose the date you start your medicines", "2. İlaçlara başlayacağınız tarihi seçin",
     "2. Wählen Sie das Datum, an dem Sie mit den Medikamenten beginnen"),
    ("Start date", "Başlangıç tarihi", "Startdatum"),
    ("3. Create the plan", "3. Planı oluşturun", "3. Plan erstellen"),
    ("Create plan", "Planı oluştur", "Plan erstellen"),
    ("Please paste your discharge summary or choose a sample.",
     "Lütfen taburcu özetinizi yapıştırın veya bir örnek seçin.",
     "Bitte fügen Sie Ihren Entlassungsbericht ein oder wählen Sie ein Beispiel."),
    ("Something went wrong while reading the text. Check the text and try again.",
     "Metin okunurken bir sorun oldu. Metni kontrol edip tekrar deneyin.",
     "Beim Lesen des Textes ist ein Fehler aufgetreten. Prüfen Sie den Text und versuchen Sie es erneut."),
    ("No medicine information was found in the text. Write each medicine on its own line, for example (in "
     "Turkish): Parol 500 mg günde 3 kez tok karnına, 5 gün (Parol 500 mg 3 times a day after eating, 5 days)",
     "Metinde ilaç bilgisi bulunamadı. Her ilacı ayrı bir satıra yazın, örneğin: Parol 500 mg günde 3 kez tok "
     "karnına, 5 gün",
     "Im Text wurden keine Medikamente gefunden. Schreiben Sie jedes Medikament in eine eigene Zeile, zum "
     "Beispiel (auf Türkisch): Parol 500 mg günde 3 kez tok karnına, 5 gün (Parol 500 mg 3-mal täglich nach dem "
     "Essen, 5 Tage)"),
    ("Your plan is ready: {} medicine(s) found.{}{}", "Planınız hazır: {0} ilaç bulundu.{1}{2}",
     "Ihr Plan ist fertig: {0} Medikament(e) gefunden.{1}{2}"),
    ("{} line(s) could not be read; they are listed below.", "{0} satır okunamadı; aşağıda listelenmiştir.",
     "{0} Zeile(n) konnten nicht gelesen werden; sie stehen unten."),
    ("The text was too long; only the first {} characters were read.",
     "Metin çok uzundu; yalnızca ilk {0} karakter okundu.",
     "Der Text war zu lang; nur die ersten {0} Zeichen wurden gelesen."),
    ("Example (in Turkish): Metformin 1000 mg günde 2 kez yemekten sonra, 30 gün\n(Metformin 1000 mg twice a "
     "day after meals, 30 days)", "Örnek: Metformin 1000 mg günde 2 kez yemekten sonra, 30 gün",
     "Beispiel (auf Türkisch): Metformin 1000 mg günde 2 kez yemekten sonra, 30 gün\n(Metformin 1000 mg "
     "2-mal täglich nach den Mahlzeiten, 30 Tage)"),
    ("The sample is in Turkish because the app reads Turkish discharge summaries.",
     "Uygulama Türkçe taburcu özetlerini okuduğu için örnek Türkçedir.",
     "Das Beispiel ist auf Türkisch, weil die App türkische Entlassungsberichte liest."),
    ("Discharge summary (original, in Turkish)", "Taburcu özeti (Türkçe asıl metin)",
     "Entlassungsbericht (Original, auf Türkisch)"),
    ("The box above keeps the Turkish original because the app reads Turkish discharge summaries.",
     "Uygulama Türkçe taburcu özetlerini okuduğu için yukarıdaki kutuda Türkçe asıl metin durur.",
     "Das Feld oben enthält das türkische Original, weil die App türkische Entlassungsberichte liest."),
    ("Translation of the sample", "Örneğin çevirisi", "Übersetzung des Beispiels"),
    ("(original text, in Turkish)", "(asıl metin, Türkçe)", "(Originaltext, auf Türkisch)"),
    ("The text has changed. Press \"Create plan\" again to update your plan.",
     "Metin değişti. Planınızı güncellemek için \"Planı oluştur\"a tekrar basın.",
     "Der Text hat sich geändert. Drücken Sie erneut auf \"Plan erstellen\", um Ihren Plan zu aktualisieren."),
    ("What would you like to do next?", "Şimdi ne yapmak istersiniz?", "Was möchten Sie als Nächstes tun?"),
    ("What do I take today?", "Bugün ne alacağım?", "Was nehme ich heute?"),
    ("List of my medicines", "İlaçlarımın listesi", "Liste meiner Medikamente"),
    ("Set up reminders", "Hatırlatıcı kur", "Erinnerungen einrichten"),
    ("These lines could not be read", "Bu satırlar okunamadı", "Diese Zeilen konnten nicht gelesen werden"),
    ("These lines were not added to the plan. If they contain medicine information, ask your doctor or "
     "pharmacist, or rewrite the line in Turkish like \"Parol 500 mg günde 3 kez tok karnına, 5 gün\" (Parol "
     "500 mg 3 times a day after eating, 5 days).",
     "Bu satırlar plana eklenmedi. İlaç bilgisi içeriyorlarsa doktorunuza veya eczacınıza sorun ya da satırı "
     "\"Parol 500 mg günde 3 kez tok karnına, 5 gün\" gibi yeniden yazın.",
     "Diese Zeilen wurden nicht in den Plan übernommen. Wenn sie Angaben zu Medikamenten enthalten, fragen Sie "
     "Ihren Arzt oder Ihre Apotheke, oder schreiben Sie die Zeile auf Türkisch neu, etwa \"Parol "
     "500 mg günde 3 kez tok karnına, 5 gün\" (Parol 500 mg 3-mal täglich nach dem Essen, 5 Tage)."),
    ("Other lines in your summary ({}), not medicine instructions",
     "Özetinizdeki diğer satırlar ({0}), ilaç talimatı değil",
     "Weitere Zeilen in Ihrem Bericht ({0}), keine Medikamenten-Anweisungen"),
    ("These lines (titles, notes, diagnosis) do not look like medicine instructions, so they are not part of "
     "the plan. Check them yourself; if one of them is a medicine, write it on its own line with its dose and "
     "how often to take it.",
     "Bu satırlar (başlık, notlar, tanı) ilaç talimatına benzemiyor, bu yüzden planda yok. Kendiniz kontrol "
     "edin; içlerinden biri ilaçsa onu dozu ve kullanım sıklığıyla ayrı bir satıra yazın.",
     "Diese Zeilen (Überschriften, Notizen, Diagnose) sehen nicht wie Medikamenten-Anweisungen aus und sind "
     "daher nicht im Plan. Prüfen Sie sie selbst; wenn eine davon ein Medikament ist, schreiben Sie es mit "
     "Dosis und Häufigkeit in eine eigene Zeile."),

    # --- Today page --------------------------------------------------------------------
    ("Day", "Gün", "Tag"),
    ("You start your medicines on {}. You can change the start date on the \"Enter summary\" page.",
     "İlaçlarınıza {0} tarihinde başlıyorsunuz. Başlangıç tarihini \"Özeti gir\" sayfasında değiştirebilirsiniz.",
     "Sie beginnen mit Ihren Medikamenten am {0}. Das Startdatum können Sie auf der Seite \"Bericht eingeben\" "
     "ändern."),
    ("Time has passed, not marked yet", "Saati geçti, henüz işaretlenmedi", "Zeit vorbei, noch nicht abgehakt"),
    ("Next medicine", "Sıradaki ilaç", "Nächstes Medikament"),
    ("You have marked all medicines for this day as taken.", "Bu günün tüm ilaçlarını alındı olarak işaretlediniz.",
     "Sie haben alle Medikamente dieses Tages als eingenommen markiert."),
    ("You have taken {} of {} doses", "{1} dozdan {0} tanesini aldınız", "Sie haben {0} von {1} Dosen genommen"),
    ("{} dose(s)", "{0} doz", "{0} Dosis/Dosen"),
    ("No medicines at this time of day.", "Günün bu saatinde ilaç yok.", "Zu dieser Tageszeit keine Medikamente."),
    ("Dose unclear", "Doz net değil", "Dosis unklar"),
    ("Duration unclear", "Süre belirsiz", "Dauer unklar"),
    ("Taken", "Alındı", "Eingenommen"),
    ("These marks are kept only while this browser is open and are not saved anywhere.",
     "Bu işaretler yalnızca tarayıcı açıkken saklanır, hiçbir yere kaydedilmez.",
     "Diese Markierungen bleiben nur erhalten, solange der Browser geöffnet ist, und werden nirgendwo gespeichert."),
    ("No medicine with a known time on this day.", "Bu gün saati bilinen ilaç yok.",
     "An diesem Tag gibt es kein Medikament mit bekannter Uhrzeit."),
    ("\"Duration unclear\": the text does not say for how many days to take it. Ask your doctor how long to "
     "continue; you can enter the number of days on the My medicines page.",
     "\"Süre belirsiz\": metinde kaç gün kullanılacağı yazmıyor. Ne kadar devam edeceğinizi doktorunuza sorun; "
     "gün sayısını İlaçlarım sayfasında girebilirsiniz.",
     "\"Dauer unklar\": Im Text steht nicht, wie viele Tage das Medikament zu nehmen ist. Fragen Sie Ihren Arzt, wie lange; die Anzahl der Tage können Sie auf der Seite Meine Medikamente eingeben."),
    ("**Medicines without a known time:** {}\n\n{}", "**Saati bilinmeyen ilaçlar:** {0}\n\n{1}",
     "**Medikamente ohne bekannte Uhrzeit:** {0}\n\n{1}"),
    ("{} (duration unclear)", "{0} (süre belirsiz)", "{0} (Dauer unklar)"),
    ("See details", "Ayrıntılara bak", "Details ansehen"),
    ("Medicines whose course has ended: {}", "Kullanım süresi biten ilaçlar: {0}",
     "Medikamente, deren Einnahmezeit vorbei ist: {0}"),
    ("Day-by-day plan", "Gün gün plan", "Plan Tag für Tag"),
    ("Which medicine to take at what time over the next 7 days, starting from the day you chose:",
     "Seçtiğiniz günden başlayarak önümüzdeki 7 gün hangi ilacı hangi saatte alacağınız:",
     "Welches Medikament Sie in den nächsten 7 Tagen wann nehmen, ab dem gewählten Tag:"),
    ("Medicines", "İlaçlar", "Medikamente"),
    ("No medicines", "İlaç yok", "Keine Medikamente"),
    ("{} (time unknown)", "{0} (saat bilinmiyor)", "{0} (Uhrzeit unbekannt)"),
    ("Eating and daily life", "Beslenme ve günlük yaşam", "Essen und Alltag"),
    ("What your summary says:", "Özetinizde yazanlar:", "Was in Ihrem Bericht steht:"),
    ("Your summary does not mention food or diet. Ask your doctor whether you should follow a diet.",
     "Özetinizde yemek veya diyetten söz edilmiyor. Bir diyete uymanız gerekip gerekmediğini doktorunuza sorun.",
     "Ihr Bericht erwähnt weder Essen noch Diät. Fragen Sie Ihren Arzt, ob Sie eine Diät "
     "einhalten sollen."),
    ("General tips (not medical advice)", "Genel öneriler (tıbbi tavsiye değildir)",
     "Allgemeine Tipps (keine medizinische Beratung)"),
    ("General tips for everyone, not about your illness or medicines. Follow your doctor's diet instructions "
     "first.", "Herkes için genel öneriler; hastalığınız veya ilaçlarınızla ilgili değildir. Önce doktorunuzun "
     "diyet talimatlarına uyun.", "Allgemeine Tipps für alle, nicht zu Ihrer Krankheit oder Ihren Medikamenten. "
     "Halten Sie sich zuerst an die Ernährungsanweisungen Ihres Arztes."),
    ("Try to eat your meals at about the same times each day. It also makes medicines taken \"with food\" or "
     "\"on an empty stomach\" easier to remember.",
     "Öğünlerinizi her gün yaklaşık aynı saatlerde yemeye çalışın. Bu, \"tok karnına\" veya \"aç karnına\" "
     "alınan ilaçları hatırlamayı da kolaylaştırır.",
     "Versuchen Sie, jeden Tag etwa zur gleichen Zeit zu essen. So können Sie sich auch Medikamente \"zum "
     "Essen\" oder \"auf nüchternen Magen\" leichter merken."),
    ("If your doctor gave you a limit for salt, sugar or fluids, follow that limit. This app cannot know your "
     "limits.", "Doktorunuz tuz, şeker veya sıvı için bir sınır verdiyse o sınıra uyun. Bu uygulama sizin "
     "sınırlarınızı bilemez.", "Wenn Ihr Arzt Ihnen eine Grenze für Salz, Zucker oder "
     "Flüssigkeit genannt hat, halten Sie sich daran. Diese App kann Ihre Grenzen nicht kennen."),
    ("Ask your doctor or pharmacist before you start any herbal product, vitamin or supplement, because some "
     "of them affect medicines.", "Bitkisel ürün, vitamin veya takviyeye başlamadan önce doktorunuza veya "
     "eczacınıza sorun; bazıları ilaçları etkiler.", "Fragen Sie Ihren Arzt oder Ihre Apotheke, "
     "bevor Sie pflanzliche Mittel, Vitamine oder Nahrungsergänzungen beginnen, denn manche beeinflussen "
     "Medikamente."),
    ("Do not stop or change a medicine because of how you eat; ask your doctor first.",
     "Beslenmeniz yüzünden bir ilacı bırakmayın veya değiştirmeyin; önce doktorunuza sorun.",
     "Setzen Sie kein Medikament wegen Ihrer Ernährung ab und ändern Sie es nicht; fragen Sie zuerst "
     "Ihren Arzt."),
    ("Move a little every day only as much as your doctor allows.",
     "Her gün yalnızca doktorunuzun izin verdiği kadar hareket edin.",
     "Bewegen Sie sich jeden Tag ein wenig, aber nur so viel, wie Ihr Arzt erlaubt."),

    # --- My medicines page -------------------------------------------------------------
    ("For each medicine we show, in plain language, what your summary says. If the text gives no time, we do "
     "not suggest one; you can enter the time your doctor told you.",
     "Her ilaç için özetinizde yazanları sade bir dille gösteriyoruz. Metinde saat yoksa biz önermiyoruz; "
     "doktorunuzun söylediği saati siz girebilirsiniz.",
     "Für jedes Medikament zeigen wir in einfacher Sprache, was in Ihrem Bericht steht. Wenn der Text keine "
     "Uhrzeit nennt, schlagen wir keine vor; Sie können die Uhrzeit eingeben, die Ihr Arzt "
     "genannt hat."),
    ("medicine", "ilaç", "Medikament"),
    ("medicines", "ilaç", "Medikamente"),
    ("timed doses today", "bugünkü saatli doz", "Dosen mit Uhrzeit heute"),
    ("need attention", "dikkat gerektiriyor", "brauchen Aufmerksamkeit"),
    ("follow-up visit", "kontrol randevusu", "Kontrolltermin"),
    ("Not clear", "Net değil", "Unklar"),
    ("**{}** {} medicine(s) have missing or unclear information. They are marked in yellow below.",
     "**{0}** {1} ilaçta eksik veya net olmayan bilgi var. Aşağıda sarıyla işaretlendiler.",
     "**{0}** Bei {1} Medikament(en) fehlen Angaben oder sind unklar. Sie sind unten gelb markiert."),
    ("Your day at a glance", "Gününüz bir bakışta", "Ihr Tag auf einen Blick"),
    ("No time in the text", "Metinde saat yok", "Keine Uhrzeit im Text"),
    ("Medicine details", "İlaç ayrıntıları", "Details zu den Medikamenten"),
    ("Show", "Göster", "Anzeigen"),
    ("All medicines", "Tüm ilaçlar", "Alle Medikamente"),
    ("Needs attention", "Dikkat gerekenler", "Braucht Aufmerksamkeit"),
    ("No medicine needs attention. Still check every detail with your doctor.",
     "Dikkat gerektiren ilaç yok. Yine de her ayrıntıyı doktorunuzla kontrol edin.",
     "Kein Medikament braucht besondere Aufmerksamkeit. Prüfen Sie trotzdem jedes Detail mit "
     "Ihrem Arzt."),
    ("Added by you", "Sizin eklediğiniz", "Von Ihnen hinzugefügt"),
    ("From your summary", "Özetinizden", "Aus Ihrem Bericht"),
    ("{} unclear", "{0} net değil", "{0} unklar"),
    ("Details complete", "Bilgiler tam", "Angaben vollständig"),
    ("Day {} of {}", "{1} günün {0}. günü", "Tag {0} von {1}"),
    ("Not started yet", "Henüz başlamadı", "Noch nicht begonnen"),
    ("Course finished", "Kullanım süresi bitti", "Einnahmezeit beendet"),
    ("Taken as needed", "Gerektiğinde alınır", "Bei Bedarf einzunehmen"),
    ("No time written in the text", "Metinde saat yazmıyor", "Im Text steht keine Uhrzeit"),
    ("Every day", "Her gün", "Jeden Tag"),
    ("every day", "her gün", "jeden Tag"),
    ("No days selected", "Gün seçilmedi", "Keine Tage ausgewählt"),
    ("1 dose a day", "günde 1 doz", "1 Dosis pro Tag"),
    ("{} doses a day", "günde {0} doz", "{0} Dosen pro Tag"),
    ("({})", "({0})", "({0})"),
    ("How to take", "Nasıl alınır", "Wie einnehmen"),
    ("Dose", "Doz", "Dosis"),
    ("Form", "Şekli", "Form"),
    ("Not stated in the text", "Metinde belirtilmemiş", "Im Text nicht angegeben"),
    ("How often", "Ne sıklıkla", "Wie oft"),
    ("Times", "Saatler", "Uhrzeiten"),
    ("Which days", "Hangi günler", "Welche Tage"),
    ("With food", "Yemekle ilişkisi", "Zum Essen"),
    ("How long", "Ne kadar süre", "Wie lange"),
    ("First day", "İlk gün", "Erster Tag"),
    ("Last day", "Son gün", "Letzter Tag"),
    ("No end date written", "Bitiş tarihi yazmıyor", "Kein Enddatum angegeben"),
    ("Course", "Kullanım süresi", "Einnahmezeit"),
    ("1 day left, including today", "Bugün dahil 1 gün kaldı", "Noch 1 Tag, heute eingeschlossen"),
    ("{} days left, including today", "Bugün dahil {0} gün kaldı", "Noch {0} Tage, heute eingeschlossen"),
    ("Starts on {}.", "{0} tarihinde başlıyor.", "Beginnt am {0}."),
    ("The written number of days is over. Ask your doctor before stopping or continuing.",
     "Yazılan gün sayısı doldu. Bırakmadan veya devam etmeden önce doktorunuza sorun.",
     "Die angegebene Anzahl Tage ist vorbei. Fragen Sie Ihren Arzt, bevor Sie aufhören oder "
     "weitermachen."),
    ("Not clear: {}. {}", "Net değil: {0}. {1}", "Unklar: {0}. {1}"),
    ("Line in the summary: {}", "Özetteki satır: {0}", "Zeile im Bericht: {0}"),
    ("Line in the summary:", "Özetteki satır:", "Zeile im Bericht:"),
    ("Source:", "Kaynak:", "Quelle:"),
    ("Change times, days or duration", "Saatleri, günleri veya süreyi değiştir", "Uhrzeiten, Tage oder Dauer ändern"),
    ("Times (separate with commas, example: 08:00, 20:00)", "Saatler (virgülle ayırın, örnek: 08:00, 20:00)",
     "Uhrzeiten (mit Komma trennen, Beispiel: 08:00, 20:00)"),
    ("No time in the text; enter the time your doctor told you",
     "Metinde saat yok; doktorunuzun söylediği saati girin",
     "Keine Uhrzeit im Text; geben Sie die Uhrzeit ein, die Ihr Arzt genannt hat"),
    ("Number of days (for the calendar)", "Gün sayısı (takvim için)", "Anzahl Tage (für den Kalender)"),
    ("Enter the number of days", "Gün sayısını girin", "Anzahl Tage eingeben"),
    ("Remove this medicine from the plan", "Bu ilacı plandan çıkar", "Dieses Medikament aus dem Plan entfernen"),
    ("Add a medicine", "İlaç ekle", "Medikament hinzufügen"),
    ("You can add a medicine your doctor told you about that is not in the summary. It is shown as \"Medicine "
     "added by you\" and is not saved anywhere.",
     "Doktorunuzun söylediği ama özette olmayan bir ilacı ekleyebilirsiniz. \"Sizin eklediğiniz ilaç\" olarak "
     "gösterilir ve hiçbir yere kaydedilmez.",
     "Sie können ein Medikament hinzufügen, das Ihr Arzt genannt hat, das aber nicht im "
     "Bericht steht. Es wird als \"Von Ihnen hinzugefügtes Medikament\" angezeigt und nirgendwo gespeichert."),
    ("Medicine name (search {} names, or type your own)", "İlaç adı ({0} isim içinde arayın veya kendiniz yazın)",
     "Name des Medikaments ({0} Namen durchsuchen oder selbst eingeben)"),
    ("Start typing, for example Parol", "Yazmaya başlayın, örneğin Parol", "Tippen Sie los, zum Beispiel Parol"),
    ("The list only helps with spelling. It is not a recommendation and holds no dose information.",
     "Liste yalnızca yazımda yardımcı olur. Bir öneri değildir ve doz bilgisi içermez.",
     "Die Liste hilft nur bei der Schreibweise. Sie ist keine Empfehlung und enthält keine Dosisangaben."),
    ("Dose (example: 500 mg, 1 tablet)", "Doz (örnek: 500 mg, 1 tablet)", "Dosis (Beispiel: 500 mg, 1 Tablette)"),
    ("Times (example: 08:00, 20:00)", "Saatler (örnek: 08:00, 20:00)", "Uhrzeiten (Beispiel: 08:00, 20:00)"),
    ("Number of days", "Gün sayısı", "Anzahl Tage"),
    ("Leave empty if you do not know", "Bilmiyorsanız boş bırakın", "Leer lassen, wenn Sie es nicht wissen"),
    ("Add medicine", "İlacı ekle", "Medikament hinzufügen"),
    ("Enter the name of the medicine.", "İlacın adını girin.", "Geben Sie den Namen des Medikaments ein."),
    ("{} was added to your plan.", "{0} planınıza eklendi.", "{0} wurde Ihrem Plan hinzugefügt."),
    ("Medicine added by you (not in the discharge summary)", "Sizin eklediğiniz ilaç (taburcu özetinde yok)",
     "Von Ihnen hinzugefügtes Medikament (nicht im Entlassungsbericht)"),
    ("Follow-up", "Kontrol", "Kontrolle"),
    ("Your follow-up appointment: **{}**", "Kontrol randevunuz: **{0}**", "Ihr Kontrolltermin: **{0}**"),
    ("Follow-up: **{}**. Ask your doctor for the exact date.", "Kontrol: **{0}**. Kesin tarihi doktorunuza sorun.",
     "Kontrolle: **{0}**. Fragen Sie Ihren Arzt nach dem genauen Datum."),
    ("No follow-up date was found in the summary. {}", "Özette kontrol tarihi bulunamadı. {0}",
     "Im Bericht wurde kein Kontrolltermin gefunden. {0}"),

    # --- Reminders page ----------------------------------------------------------------
    ("At the dose time", "Doz saatinde", "Zur Einnahmezeit"),
    ("10 minutes before", "10 dakika önce", "10 Minuten vorher"),
    ("30 minutes before", "30 dakika önce", "30 Minuten vorher"),
    ("Add your plan to the calendar on your phone or computer. Your calendar will remind you at each dose "
     "time. No internet or account needed.",
     "Planınızı telefonunuzdaki veya bilgisayarınızdaki takvime ekleyin. Takviminiz her doz saatinde size "
     "hatırlatır. İnternet veya hesap gerekmez.",
     "Fügen Sie Ihren Plan dem Kalender auf Ihrem Handy oder Computer hinzu. Ihr Kalender erinnert Sie zu jeder "
     "Einnahmezeit. Kein Internet und kein Konto nötig."),
    ("Start date: **{}**", "Başlangıç tarihi: **{0}**", "Startdatum: **{0}**"),
    ("Change the start date", "Başlangıç tarihini değiştir", "Startdatum ändern"),
    ("When should the reminder appear?", "Hatırlatma ne zaman görünsün?", "Wann soll die Erinnerung erscheinen?"),
    ("**Time unknown, not added to the calendar:** {}. The text gives no time. You can enter the time your "
     "doctor told you on the My medicines page.",
     "**Saati bilinmiyor, takvime eklenmedi:** {0}. Metinde saat yok. Doktorunuzun söylediği saati İlaçlarım "
     "sayfasında girebilirsiniz.",
     "**Uhrzeit unbekannt, nicht im Kalender:** {0}. Der Text nennt keine Uhrzeit. Sie können die Uhrzeit, die "
     "Ihr Arzt genannt hat, auf der Seite Meine Medikamente eingeben."),
    ("**Number of days unknown, not added to the calendar:** {}. You can enter the number of days on the My "
     "medicines page.", "**Gün sayısı bilinmiyor, takvime eklenmedi:** {0}. Gün sayısını İlaçlarım sayfasında "
     "girebilirsiniz.", "**Anzahl Tage unbekannt, nicht im Kalender:** {0}. Sie können die Anzahl Tage auf der "
     "Seite Meine Medikamente eingeben."),
    ("**No days selected, not added to the calendar:** {}", "**Gün seçilmedi, takvime eklenmedi:** {0}",
     "**Keine Tage ausgewählt, nicht im Kalender:** {0}"),
    ("Go to My medicines", "İlaçlarım'a git", "Zu Meine Medikamente"),
    ("The follow-up date was not added to the calendar. Ask your doctor for the date. (The summary says: {})",
     "Kontrol tarihi takvime eklenmedi. Tarihi doktorunuza sorun. (Özette yazan: {0})",
     "Der Kontrolltermin wurde nicht in den Kalender übernommen. Fragen Sie Ihren Arzt nach dem "
     "Datum. (Im Bericht steht: {0})"),
    ("What will be added to the calendar", "Takvime eklenecekler", "Was in den Kalender kommt"),
    ("Before downloading, compare each item with the original line in the summary.",
     "İndirmeden önce her maddeyi özetteki asıl satırla karşılaştırın.",
     "Vergleichen Sie vor dem Herunterladen jeden Eintrag mit der Originalzeile im Bericht."),
    ("dose unclear", "doz net değil", "Dosis unklar"),
    ("Source: {}", "Kaynak: {0}", "Quelle: {0}"),
    ("Follow-up appointment", "Kontrol randevusu", "Kontrolltermin"),
    ("Source: follow-up line", "Kaynak: kontrol satırı", "Quelle: Kontroll-Zeile"),
    ("I have checked the information", "Bilgileri kontrol ettim", "Ich habe die Angaben geprüft"),
    ("📅 Download calendar", "📅 Takvimi indir", "📅 Kalender herunterladen"),
    ("To download, first tick \"I have checked the information\".",
     "İndirmek için önce \"Bilgileri kontrol ettim\" kutusunu işaretleyin.",
     "Zum Herunterladen setzen Sie zuerst den Haken bei \"Ich habe die Angaben geprüft\"."),
    ("How do I add the downloaded file to my calendar?", "İndirilen dosyayı takvimime nasıl eklerim?",
     "Wie füge ich die heruntergeladene Datei meinem Kalender hinzu?"),
    ("- **Android phone:** Tap the downloaded file, open it with Google Calendar and tap **Add**.\n- **iPhone:** "
     "Tap the file and choose **Add All**.\n- **Computer (Outlook, Google Calendar):** Use the calendar's "
     "**Import** option and choose the file.",
     "- **Android telefon:** İndirilen dosyaya dokunun, Google Takvim ile açın ve **Ekle**'ye dokunun.\n"
     "- **iPhone:** Dosyaya dokunun ve **Tümünü Ekle**'yi seçin.\n- **Bilgisayar (Outlook, Google Takvim):** "
     "Takvimin **İçe aktar** seçeneğini kullanıp dosyayı seçin.",
     "- **Android-Handy:** Tippen Sie auf die heruntergeladene Datei, öffnen Sie sie mit Google Kalender und "
     "tippen Sie auf **Hinzufügen**.\n- **iPhone:** Tippen Sie auf die Datei und wählen Sie **Alle hinzufügen**."
     "\n- **Computer (Outlook, Google Kalender):** Nutzen Sie die Option **Importieren** des Kalenders und wählen "
     "Sie die Datei."),
    ("There is no medicine with a time that can be added to the calendar.",
     "Takvime eklenebilecek saatli ilaç yok.", "Es gibt kein Medikament mit Uhrzeit, das in den Kalender kann."),
    ("Medicine: {}", "İlaç: {0}", "Medikament: {0}"),
    ("Medicine", "İlaç", "Medikament"),
    ("With food: {}", "Yemekle ilişkisi: {0}", "Zum Essen: {0}"),
    ("Follow-up date written in the discharge summary.", "Taburcu özetinde yazan kontrol tarihi.",
     "Im Entlassungsbericht angegebener Kontrolltermin."),

    # --- Print & share page ------------------------------------------------------------
    ("Print and share", "Yazdır ve paylaş", "Drucken und teilen"),
    ("Questions for my doctor", "Doktoruma soracaklarım", "Fragen an meinen Arzt"),
    ("These questions come from the information that is missing or unclear in your summary. Take them to your "
     "doctor or pharmacist.", "Bu sorular özetinizdeki eksik veya net olmayan bilgilerden çıkarıldı. "
     "Doktorunuza veya eczacınıza götürün.", "Diese Fragen ergeben sich aus fehlenden oder unklaren Angaben in "
     "Ihrem Bericht. Nehmen Sie sie mit zu Ihrem Arzt oder in die Apotheke."),
    ("No unclear information was found. You can still ask your doctor anything you want.",
     "Net olmayan bilgi bulunamadı. Yine de doktorunuza istediğiniz her şeyi sorabilirsiniz.",
     "Es wurden keine unklaren Angaben gefunden. Sie können Ihren Arzt trotzdem alles fragen."),
    ("Printable medicine chart", "Yazdırılabilir ilaç çizelgesi", "Medikamentenplan zum Ausdrucken"),
    ("One page with every medicine by part of the day, a column to tick, and the questions above. Open the "
     "file and press Print.", "Her ilacın günün hangi bölümünde alınacağını gösteren, işaretleme sütunu olan ve "
     "yukarıdaki soruları içeren tek sayfa. Dosyayı açıp Yazdır'a basın.", "Eine Seite mit jedem Medikament nach "
     "Tageszeit, einer Spalte zum Abhaken und den Fragen oben. Öffnen Sie die Datei und drücken Sie Drucken."),
    ("Download the chart to print", "Yazdırmak için çizelgeyi indir", "Plan zum Drucken herunterladen"),
    ("My medicine chart", "İlaç çizelgem", "Mein Medikamentenplan"),
    ("Share with a family member", "Bir yakınınızla paylaşın", "Mit Angehörigen teilen"),
    ("A relative can scan this code with a phone camera to see your plan as text. The code is drawn on this "
     "device; nothing is uploaded.", "Bir yakınınız bu kodu telefon kamerasıyla okutarak planınızı metin olarak "
     "görebilir. Kod bu cihazda çizilir; hiçbir şey yüklenmez.", "Angehörige können diesen Code mit der "
     "Handykamera scannen und Ihren Plan als Text sehen. Der Code wird auf diesem Gerät erzeugt; nichts wird "
     "hochgeladen."),
    ("The plan is too long for one QR code. Use the printable chart instead.",
     "Plan tek bir QR kod için çok uzun. Bunun yerine yazdırılabilir çizelgeyi kullanın.",
     "Der Plan ist zu lang für einen QR-Code. Nutzen Sie stattdessen den Plan zum Ausdrucken."),
    ("Text inside the code", "Kodun içindeki metin", "Text im Code"),
    ("Listen to the plan", "Planı dinleyin", "Plan anhören"),
    ("Your browser reads the plan aloud with its own voice. Nothing is sent anywhere.",
     "Tarayıcınız planı kendi sesiyle okur. Hiçbir şey bir yere gönderilmez.",
     "Ihr Browser liest den Plan mit seiner eigenen Stimme vor. Nichts wird irgendwohin gesendet."),
    ("Discharge plan", "Taburcu planı", "Entlassungsplan"),
    ("time not written", "saat yazmıyor", "Uhrzeit nicht angegeben"),
    ("Follow-up: {}", "Kontrol: {0}", "Kontrolle: {0}"),
    ("Print", "Yazdır", "Drucken"),
    ("Taken ✓", "Alındı ✓", "Eingenommen ✓"),
    ("Follow-up visit:", "Kontrol randevusu:", "Kontrolltermin:"),
    ("No open questions found.", "Açık soru bulunamadı.", "Keine offenen Fragen gefunden."),
    ("the medicine in this line", "bu satırdaki ilaç", "das Medikament in dieser Zeile"),
    ("What is the name of the medicine in this line: \"{}\"?", "Bu satırdaki ilacın adı nedir: \"{0}\"?",
     "Wie heißt das Medikament in dieser Zeile: \"{0}\"?"),
    ("How much {} should I take each time?", "{0} ilacından her seferinde ne kadar almalıyım?",
     "Wie viel {0} soll ich jedes Mal nehmen?"),
    ("How many times a day should I take {}?", "{0} ilacını günde kaç kez almalıyım?",
     "Wie oft am Tag soll ich {0} nehmen?"),
    ("{} is every {} hours. At which clock times should I take it?",
     "{0} {1} saatte bir alınıyor. Hangi saatlerde almalıyım?",
     "{0} ist alle {1} Stunden zu nehmen. Zu welchen Uhrzeiten soll ich es nehmen?"),
    ("At what time(s) of day should I take {}?", "{0} ilacını günün hangi saat(ler)inde almalıyım?",
     "Zu welcher Tageszeit soll ich {0} nehmen?"),
    ("For how many days should I take {}, and when should I stop?",
     "{0} ilacını kaç gün kullanmalıyım, ne zaman bırakmalıyım?",
     "Wie viele Tage soll ich {0} nehmen, und wann soll ich aufhören?"),
    ("Should I take {} before, with or after food?", "{0} ilacını yemekten önce mi, yemekle mi, sonra mı almalıyım?",
     "Soll ich {0} vor, zu oder nach dem Essen nehmen?"),
    ("What is the exact date of my follow-up visit?", "Kontrol randevumun kesin tarihi nedir?",
     "Wann genau ist mein Kontrolltermin?"),
    ("When is my follow-up visit, and with which clinic?", "Kontrol randevum ne zaman ve hangi poliklinikte?",
     "Wann ist mein Kontrolltermin, und in welcher Ambulanz?"),
    ("What does this line in my summary mean: \"{}\"?", "Özetimdeki bu satır ne anlama geliyor: \"{0}\"?",
     "Was bedeutet diese Zeile in meinem Bericht: \"{0}\"?"),

    # --- Emergency page ----------------------------------------------------------------
    ("None of the listed warning-sign words were found in this text. This is not a guarantee.",
     "Listedeki uyarı belirtisi kelimelerinin hiçbiri bu metinde bulunmadı. Bu bir garanti değildir.",
     "Keines der aufgeführten Warnzeichen-Wörter wurde in diesem Text gefunden. Das ist keine Garantie."),
    ("If you feel unwell, do not wait: call {} or go to the nearest emergency department.",
     "Kendinizi kötü hissederseniz beklemeyin: {0} numarasını arayın veya en yakın acil servise gidin.",
     "Wenn es Ihnen schlecht geht, warten Sie nicht: Rufen Sie die {0} an oder gehen Sie in die nächste "
     "Notaufnahme."),
    ("If you have any of these symptoms, call {} immediately or go to the nearest emergency department.",
     "Bu belirtilerden herhangi biri varsa hemen {0} numarasını arayın veya en yakın acil servise gidin.",
     "Wenn Sie eines dieser Symptome haben, rufen Sie sofort die {0} an oder gehen Sie in die nächste "
     "Notaufnahme."),
    ("Warning signs mentioned in your discharge summary:", "Taburcu özetinizde geçen uyarı belirtileri:",
     "In Ihrem Entlassungsbericht genannte Warnzeichen:"),
    ("When you enter your discharge summary, any listed warning-sign words it mentions will be shown here.",
     "Taburcu özetinizi girdiğinizde, içinde geçen listedeki uyarı belirtisi kelimeleri burada gösterilir.",
     "Wenn Sie Ihren Entlassungsbericht eingeben, werden hier die darin genannten Warnzeichen-Wörter angezeigt."),
    ("📞 Call {}", "📞 {0} numarasını ara", "📞 {0} anrufen"),
    ("Emergency number for {}: {}.{} If your device cannot make calls, dial {} by hand. You can change the "
     "country at the top of the page.",
     "{0} için acil durum numarası: {1}.{2} Cihazınız arama yapamıyorsa {3} numarasını elle arayın. Ülkeyi "
     "sayfanın üstündeki Ayarlar'dan değiştirebilirsiniz.",
     "Notrufnummer für {0}: {1}.{2} Wenn Ihr Gerät nicht telefonieren kann, wählen Sie die {3} von Hand. Das "
     "Land können Sie oben auf der Seite in den Einstellungen ändern."),
    (" Other emergency numbers in {}: {}.", " {0} için diğer acil numaralar: {1}.",
     " Weitere Notrufnummern in {0}: {1}."),
    ("Nearest hospital and pharmacy", "En yakın hastane ve eczane", "Nächstes Krankenhaus und nächste Apotheke"),
    ("These buttons open a map search in your browser or maps app. The app itself sends nothing; the map may "
     "ask to use your location.", "Bu düğmeler tarayıcınızda veya harita uygulamanızda bir harita araması "
     "açar. Uygulamanın kendisi hiçbir şey göndermez; harita konumunuzu kullanmak için izin isteyebilir.",
     "Diese Schaltflächen öffnen eine Kartensuche in Ihrem Browser oder Ihrer Karten-App. Die App selbst sendet "
     "nichts; die Karte fragt eventuell nach Ihrem Standort."),
    ("🏥 Nearest hospital", "🏥 En yakın hastane", "🏥 Nächstes Krankenhaus"),
    ("💊 Nearest pharmacy", "💊 En yakın eczane", "💊 Nächste Apotheke"),
    ("💊 Nearest pharmacy on duty (nöbetçi)", "💊 Nöbetçi eczane", "💊 Nächste Notdienst-Apotheke (nöbetçi)"),
    ("My family and contacts", "Ailem ve yakınlarım", "Meine Familie und Kontakte"),
    ("Add family members or people close to you whom you want to call in an emergency. Numbers are read as {} "
     "numbers ({}) unless you start them with +. They are kept only while this browser is open and are not "
     "saved anywhere.",
     "Acil durumda aramak istediğiniz aile üyelerinizi veya yakınlarınızı ekleyin. Numaralar + ile "
     "başlamadıkça {0} numarası ({1}) olarak okunur. Yalnızca tarayıcı açıkken saklanır, hiçbir yere "
     "kaydedilmez.",
     "Fügen Sie Familienmitglieder oder nahestehende Personen hinzu, die Sie im Notfall anrufen möchten. Nummern "
     "gelten als Nummern aus {0} ({1}), außer sie beginnen mit +. Sie bleiben nur erhalten, solange der Browser "
     "geöffnet ist, und werden nirgendwo gespeichert."),
    ("Delete", "Sil", "Löschen"),
    ("Name (example: My daughter)", "Ad (örnek: Kızım)", "Name (Beispiel: Meine Tochter)"),
    ("Phone number ({}, {})", "Telefon numarası ({0}, {1})", "Telefonnummer ({0}, {1})"),
    ("Add number", "Numarayı ekle", "Nummer hinzufügen"),
    ("Enter the person's name.", "Kişinin adını girin.", "Geben Sie den Namen der Person ein."),
    ("The phone number is not valid. Example for {}: {}", "Telefon numarası geçerli değil. {0} için örnek: {1}",
     "Die Telefonnummer ist ungültig. Beispiel für {0}: {1}"),
    ("An international number must have 7 to 15 digits after the +.",
     "Uluslararası numarada + işaretinden sonra 7 ile 15 rakam olmalıdır.",
     "Eine internationale Nummer muss nach dem + 7 bis 15 Ziffern haben."),
    ("15 (medical emergency, SAMU)", "15 (tıbbi acil, SAMU)", "15 (medizinischer Notfall, SAMU)"),
    ("144 (ambulance)", "144 (ambulans)", "144 (Rettungsdienst)"),
    ("112 (from mobile phones)", "112 (cep telefonlarından)", "112 (vom Handy)"),
    ("108 (ambulance in most states)", "108 (çoğu eyalette ambulans)", "108 (Rettungsdienst in den meisten Staaten)"),

    # --- red-flag words (English labels) -----------------------------------------------
    ("shortness of breath", "nefes darlığı", "Atemnot"),
    ("inability to breathe", "nefes alamama", "nicht atmen können"),
    ("difficulty breathing", "nefes almakta zorluk", "Schwierigkeiten beim Atmen"),
    ("chest pain", "göğüs ağrısı", "Brustschmerzen"),
    ("chest tightness", "göğüs sıkışması", "Engegefühl in der Brust"),
    ("loss of consciousness", "bilinç kaybı", "Bewusstlosigkeit"),
    ("confusion / clouded consciousness", "bilinç bulanıklığı", "Verwirrtheit / getrübtes Bewusstsein"),
    ("fainting", "bayılma", "Ohnmacht"),
    ("high fever", "yüksek ateş", "hohes Fieber"),
    ("bleeding", "kanama", "Blutung"),
    ("vomiting blood", "kan kusma", "Bluterbrechen"),
    ("coughing up blood", "kanlı balgam", "Bluthusten"),
    ("black stool", "siyah dışkı", "schwarzer Stuhl"),
    ("severe headache", "şiddetli baş ağrısı", "starke Kopfschmerzen"),
    ("paralysis / stroke", "felç", "Lähmung / Schlaganfall"),
    ("speech difficulty", "konuşma bozukluğu", "Sprachstörung"),
    ("weakness", "güçsüzlük", "Schwäche"),
    ("palpitations", "çarpıntı", "Herzrasen"),
    ("severe abdominal pain", "şiddetli karın ağrısı", "starke Bauchschmerzen"),
    ("blood in the urine", "idrarda kan", "Blut im Urin"),
    ("blood in the stool", "dışkıda kan", "Blut im Stuhl"),
    ("unable to pass urine", "idrar yapamama", "kein Wasserlassen möglich"),
    ("swelling in a leg", "bacakta şişlik", "Schwellung an einem Bein"),
    ("drooping of the face", "yüzde kayma", "herabhängende Gesichtshälfte"),
    ("loss of vision", "görme kaybı", "Sehverlust"),
    ("Mentioned in your summary only as absent or in the past, so not shown as a warning: {}. If you have any of these now, call {}.",
     "Özetinizde yalnızca olmadığı ya da geçmişte kaldığı söylenen, bu yüzden uyarı olarak gösterilmeyenler: {0}. Bunlardan biri şimdi varsa {1} numarasını arayın.",
     "In Ihrem Bericht nur als nicht vorhanden oder früher erwähnt, daher nicht als Warnzeichen gezeigt: {0}. Wenn Sie eines davon jetzt haben, rufen Sie {1} an."),

    # --- countries ---------------------------------------------------------------------
    ("Türkiye", "Türkiye", "Türkei"),
    ("Germany", "Almanya", "Deutschland"),
    ("Netherlands", "Hollanda", "Niederlande"),
    ("France", "Fransa", "Frankreich"),
    ("Austria", "Avusturya", "Österreich"),
    ("Belgium", "Belçika", "Belgien"),
    ("United Kingdom", "Birleşik Krallık", "Vereinigtes Königreich"),
    ("Ireland", "İrlanda", "Irland"),
    ("United States", "Amerika Birleşik Devletleri", "Vereinigte Staaten"),
    ("Canada", "Kanada", "Kanada"),
    ("Australia", "Avustralya", "Australien"),
    ("New Zealand", "Yeni Zelanda", "Neuseeland"),
    ("Japan", "Japonya", "Japan"),
    ("South Korea", "Güney Kore", "Südkorea"),
    ("India", "Hindistan", "Indien"),
]

TR = {en: tr for en, tr, de in ENTRIES}
DE = {en: de for en, tr, de in ENTRIES}
