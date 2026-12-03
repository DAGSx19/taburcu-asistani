# 💊 Discharge Assistant (Taburcu Asistanı)

A small competition prototype that turns a hospital discharge summary written by a doctor (in Turkish) into a simple medicine plan the patient can understand, plus a calendar file (.ics).

## Screenshots

A short demo (about 19 seconds): paste Sample 1 → Create plan → Today → tick one dose → My medicines. [Watch the demo GIF](docs/demo.gif)

A narrated 3-minute walkthrough for the jury, with English captions, follows [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md): [docs/demo_video.mp4](docs/demo_video.mp4). The narration was made with an ElevenLabs voice; the app itself uses no external service.

![Enter summary after Create plan with Sample 1](docs/screenshots/01_enter_summary.png)
*Enter summary: Sample 1 loaded, "Create plan" pressed, 4 medicines found.*

![Today page with the four compartments](docs/screenshots/02_today.png)
*Today: the "Next medicine" box and the four compartments (morning, midday, evening, night).*

![My medicines with the yellow unclear box, Sample 2](docs/screenshots/03_my_medicines.png)
*My medicines with Sample 2: the yellow box lists medicines whose dose or time is not clear in the text.*

![Reminders page with the confirmation checkbox](docs/screenshots/04_reminders.png)
*Reminders: the calendar can be downloaded only after ticking "I have checked the information".*

![Emergency page with red flags from Sample 3](docs/screenshots/05_emergency_redflag.png)
*Emergency with Sample 3: warning signs found in the text and the 112 button.*

> **This app is not medical advice. Make your decisions together with your doctor.**
>
> The interface is available in **English, Turkish and German** (⚙️ Settings → Language; "Automatic" follows the chosen country). The discharge summaries the app reads, and the sample texts, are in Turkish; the parsing rules are written for Turkish text. Each sample has an English translation under the text box.

- It does not diagnose and adds no new medical information; it only interprets the text you enter.
- It **never guesses** a dose, frequency or duration that is unclear in the text; it shows a yellow warning instead.
- **It does not invent times:** a frequency such as "günde 2 kez" (twice a day) never becomes clock times. Times are shown only when the text writes them (`08:00`, `saat 9'da`), names a single time of day (`akşamları` → 21:00), or gives an interval that divides 24 (`8 saatte bir` → starting at 08:00). The user can enter the time for a medicine that has none.
- **It does not skip lines silently:** every line that looks like a medicine instruction (a dose unit, "günde 2 kez", "8 saatte bir", "tok karnına", a clock time, or a bare medicine-like name) but cannot be read is shown, with the reason, under "These lines could not be read". A line that seems to contain more than one medicine is not added to the plan; it is shown there too. Titles, patient and diagnosis lines are listed in a collapsed "Other lines in your summary" box.
- It runs fully locally: no external API, internet connection, login or database. The only links that leave the app are the **Nearest hospital / pharmacy** buttons on the Emergency page: they open a map search ("en yakın hastane", "nöbetçi eczane", or "hospital near me") in the user's own browser when the user taps them; the app itself sends nothing.
- The entered text is not written to disk or logged (it lives only in the memory of the open browser session). Streamlit usage statistics are turned off in `.streamlit/config.toml`.

## The problem and who has it

In Türkiye, a patient leaving hospital gets a discharge summary ("epikriz") written by a doctor, for doctors. It uses short forms such as `2x1` and `tok karnına`, durations in days, and warning signs buried in a paragraph. At home, the patient, often older and on several medicines, or the family member who manages their medicines, has to work out what to take, when, for how long, and which symptoms mean "go back now". The app does not replace the doctor's explanation. It puts the same text into a form that is easier to follow, and it points out what the text leaves unclear.

## Method

The app is rule-based. It does not use machine learning, a language model or any external service.

1. Each line of the summary is read with regular expressions written for Turkish (`parser.py`):
   - dose units, `günde X kez`, `X saatte bir`, `2x1`, time-of-day words, clock times, durations, relation to food, and the follow-up date;
   - the medicine name is the word before the dose.
2. A value that is missing or contradictory is never guessed. It stays empty and is shown in yellow as "not clear, ask your doctor or pharmacist".
3. A line that seems to hold two medicines is kept out of the plan.
4. Every line is accounted for: medicine, follow-up date, "could not be read" (with the reason), or other text.
5. Clock times are only taken from what the text says (`schedule.py`):
   - a written time;
   - a single time of day, such as "akşam" (evening) → 21:00;
   - an interval that divides 24 hours, such as "8 saatte bir" (every 8 hours).
6. Red-flag phrases are found with a keyword list that handles Turkish upper and lower case (`redflags.py`). A mention is set aside only if its sentence clearly says the symptom is absent or past and gives no instruction.
7. The result is shown as a pill-organizer day view, medicine cards with the source line, a calendar file, a printable chart with questions for the doctor, and an emergency page.

## Installation (about 2 minutes)

Requires Python 3.10 or newer.

```bash
cd taburcu-asistani
python -m venv .venv
# macOS / Linux:
source .venv/bin/activate
# Windows:
.venv\Scripts\activate

pip install -r requirements.txt
```

The only dependencies are `streamlit` and `pytest`.

## Running

```bash
streamlit run app.py
```

If the browser does not open, go to http://localhost:8501.

## Tests

```bash
pytest
python eval/run_eval.py                 # evaluation on held-out set v2 (see Evaluation)
python eval/run_eval.py --set heldout   # first held-out set, now used for error analysis
python eval/run_eval.py --set dev       # development set
```

## Pages

Switch pages from the top menu (on phones, from the buttons at the top of the page):

| Page | What it does |
|---|---|
| 📝 Enter summary | Paste a discharge summary or choose a sample, choose the start date, press **Create plan**. Medicine-like lines that could not be read are listed below the plan; other lines (titles, diagnosis) are in a collapsed box. |
| ☀️ Today | Four compartments, like a pill organizer: Morning, Midday, Evening, Night. The next medicine is shown in large type, and each dose has a **Taken** checkbox. Medicines whose number of days is not written are marked **Duration unclear**. A day-by-day plan for the next 7 days is shown at the bottom. |
| 💊 My medicines | A summary strip (medicines, timed doses today, how many need attention, follow-up visit), a "Your day at a glance" table (morning / midday / evening / night) and a filter for medicines that need attention. Each medicine card has **How to take** (dose, form such as tablet or syrup only if the text names it, how often, times, which days, relation to food) and **Course** (how long, first day, last day, "Day X of N" and days left; no end date is guessed), plus the original line from the summary. Unclear information is marked in yellow. Times, number of days and weekdays can be changed here. A medicine that is not in the summary can be added under **Add a medicine** (it is shown as "Medicine added by you"). |
| ⏰ Reminders | Downloads a calendar file (.ics). Every medicine that will go into the calendar is listed with its source line; the download button stays disabled until **I have checked the information** is ticked. The confirmation resets whenever the plan, times or medicines change. Medicines without a time or number of days, and intervals that do not divide 24 (e.g. every 5 hours), are not added to the calendar, and the reason is shown. Relative follow-up dates such as "2 hafta sonra" (in 2 weeks) are not added either; a warning is shown. |
| 🖨️ Print & share | **Questions for my doctor**: one question for every unclear point (dose, frequency, time, duration, food, follow-up date, unreadable lines). A **printable one-page chart** (medicine × morning/midday/evening/night, with a tick column and the questions) to download and print. A **QR code** a relative can scan to see the plan as text (drawn on the device by `qr.py`; nothing is uploaded). **Read aloud** with the browser's own speech engine (no online service). |
| 🚨 Emergency | If the summary contains any of the listed warning-sign words, a 112 warning is shown; signs are shown in English and Turkish, e.g. "chest pain (göğüs ağrısı)". Otherwise it says "None of the listed warning-sign words were found in this text. This is not a guarantee."; the 112 warning and the **Call 112** button are always visible. You can add family members' numbers and call them with one tap. **Nearest hospital** and **Nearest pharmacy (on duty)** buttons open a map search. |

**Country:** the selector at the top of every page sets the emergency number used in all warnings and in the **Call** button (e.g. Türkiye 112, United States 911, United Kingdom 999, Australia 000), and how family phone numbers are read: a local number is converted to international form with that country's calling code (e.g. `0555 000 00 00` → `+905550000000`); a number starting with `+` is kept as typed. The table lives in `countries.py` (15 countries, no external data). Times in the calendar file always use the Europe/Istanbul time zone.

Plans, manually added medicines, "Taken" marks and family numbers are kept only in memory while the browser is open; nothing is saved, and they are cleared when the page is reloaded.

**Settings** (⚙️ at the top right): Large text, Country, Language and **Relaxing music**. The music is a soft ambient pad that the app synthesises itself with the Python standard library (`music.py`); nothing is downloaded, and it is off by default.

**Adding a medicine:** the name field searches a built-in list of about 200 medicine names common in Turkey (`medicines.py`, names only, no doses or advice), and any other name can be typed in. You can also pick the form (tablet, syrup, inhaler...).

**Eating and daily life** (Today page): first what the summary itself says (each medicine's relation to food, and any diet lines such as "tuzsuz diyet"), then a collapsed box of five general tips clearly labelled "General tips (not medical advice)". They are not about any illness or medicine (e.g. eat at regular times; follow your doctor's limits for salt, sugar or fluids; ask before starting supplements), so the app still adds no disease- or drug-specific medical information.

Accessibility: the **Atkinson Hyperlegible Next** typeface, designed for low-vision readers, ships with the app (`static/`, SIL OFL licence; no internet needed). The **Large text** switch at the top enlarges all text. Colours are high-contrast, and each time of day (morning, midday, evening, night) uses the same colour on every page.

## Demo steps (3 sample texts)

1. **Sample 1: Normal discharge summary**
   - On **Enter summary**, choose the sample and press **Create plan**. It says "Your plan is ready: 4 medicine(s) found". Non-medicine lines such as the title, patient and diagnosis appear in the collapsed "Other lines in your summary" box, not as errors.
   - On **Today**, medicines are grouped by time of day. Augmentin and Metformin have their times written in the text; Pantoprazol says "sabah" (morning) → 09:00; Parol `6 saatte bir` (every 6 hours) → 08:00, 14:00, 20:00, 02:00. Tick a dose as **Taken** and the progress bar fills.
   - On **My medicines**, change a medicine's times (e.g. `07:30, 19:30`). The Today page updates immediately.
   - On **Reminders**, check the list, tick **I have checked the information**, choose "10 minutes before" and press **Download calendar**. The follow-up date (Dec 15, 2026) is added as an all-day event.
2. **Sample 2: Dose / frequency unclear**
   - On My medicines, a yellow box says "This information is not clear in the text. Ask your doctor or pharmacist." and lists, medicine by medicine, what is unclear.
   - No times are **invented**: Ramipril has no frequency, and Lasix says "sabah-akşam" (morning and evening) but gives no times. Coumadin says "yarım ya da 1 tablet" (half or 1 tablet), so the dose is **not guessed**; its duration is missing, so it carries the **Duration unclear** label on Today.
   - Reminders explains that medicines without a time or duration are not added to the calendar. The follow-up says "2 hafta sonra", so the warning "The follow-up date was not added to the calendar. Ask your doctor for the date." appears.
3. **Sample 3: Contains red flags**
   - Red box: "If you have any of these symptoms, call 112 immediately or go to the nearest emergency department." A red strip also appears at the top of the other pages. The **Emergency** page has the 112 button.

If you press **Create plan** with empty or unrecognised text, the app does not crash; it tells you what to do.

## How it works

| File | Role |
|---|---|
| `app.py` | Entry point: interface language, page menu, top and bottom disclaimer, ⚙️ Settings, music player |
| `views/` | Pages: `ozet.py` (Enter summary), `bugun.py` (Today), `ilaclar.py` (My medicines), `hatirlatici.py` (Reminders), `paylas.py` (Print & share), `acil.py` (Emergency) |
| `i18n.py`, `i18n_data.py` | Interface translations. The code is written in English; `t()` looks each text up in a table of (English, Turkish, German). Texts with values use templates (`"Day {} of {}"` → `"{1} günün {0}. günü"`); in HTML only the visible text between tags is translated; anything missing stays in English. Medical warnings are translated word for word. |
| `share.py` | Questions for the doctor, the printable chart, the plain-text plan for QR / read aloud, diet lines from the summary and the general tips |
| `qr.py` | A small QR code encoder (byte mode, error correction M) written with the standard library, so no extra dependency is needed; drawn as SVG |
| `music.py` | Synthesises the relaxing music as a seamless WAV loop (standard library only) |
| `medicines.py` | The searchable list of medicine names for "Add a medicine" |
| `ui.py` | Shared styling (CSS), session state that survives page switches, display helpers |
| `parser.py` | Uses regular expressions to find, in each line, units (`mg`, `ml`, `tablet`, `kapsül`, `puf`...), `günde X kez`, `X saatte bir`, `3x1`, `sabah-akşam`, `X gün / hafta`, relation to food (`tok`, `aç`, `yemekten sonra`, `yemekle`) and the follow-up date. The medicine name is the word just before the dose (dosage-form words such as `tablet` or `inhaler` are skipped). Missing fields stay `None` and are added to `unclear_fields`. |
| `schedule.py` | Never invents times; only turns what the text says into clock times: written times, a single time of day (morning 09:00, midday 14:00, evening 21:00, night 22:00) and intervals that divide 24 (1, 2, 3, 4, 6, 8, 12 hours; starting at 08:00). Gives no times for intervals such as 5 or 7 hours. Sorts times into the time-of-day compartments. |
| `redflags.py` | Looks for red-flag phrases, handling Turkish upper/lower case correctly (İ→i, I→ı). Sets aside mentions whose sentence clearly says the symptom is absent or past and gives no instruction (conservative negation). |
| `ics_export.py` | RFC 5545 calendar (Europe/Istanbul, CRLF, 75-octet line folding, text escaping). One repeating event with a reminder for each dose time. |
| `countries.py` | Built-in country table: emergency numbers, calling codes and phone number lengths; turns a typed phone number into an international `tel:` link. |
| `.streamlit/config.toml` | Colour theme and typeface; usage statistics and the first-run e-mail prompt are off; the app is served on this computer only. |
| `samples/` | 3 made-up Turkish discharge summaries; `samples/en/` has their English translations |
| `eval/` | The evaluation: `dev/`, `heldout/` and `heldout_v2/` each hold made-up, hand-labelled lines (`lines.json`), red-flag sentences (`redflags.json`) and the expected numbers (`baseline.json`); `run_eval.py` (standard library only) runs them |
| `docs/` | Screenshots, demo GIF and video, the jury demo script, `METHOD_EXPLAINED.md` (each module explained, in Turkish) and `DEVPOST.md` (the submission text) |
| `tests/` | pytest tests (parsing, times, red flags, .ics, countries, QR code, translations, all pages in English, Turkish and German) |

### Deliberate safety rules

- If a line has conflicting frequencies (e.g. `2x1` and `günde 3 kez`), the frequency is treated as unclear.
- Ambiguous doses such as `ya da`, `veya` or `1-2 tablet` leave the dose empty.
- Lab values such as `mg/dl` or `mmHg` are not mistaken for medicines.
- Times are never derived from a frequency; intervals that do not divide 24 (5, 7 hours...) are never exported to the calendar.
- A line with more than one medicine is not added to the plan; it is listed among the unreadable lines.
- The calendar cannot be downloaded until the user ticks "I have checked the information".
- Durations in months such as `3 ay` are not converted to days (months differ in length); the user enters the number of days for the calendar.

## Evaluation

**Metric.** We count errors that would put a wrong instruction into a patient's plan:

- **Unsafe medicine errors**: a wrong or invented value, per 100 medicine lines.
- **Missed red flags**: per 100 texts that tell the patient to seek urgent care.
- **False alarms**: per 100 texts that do not.

We also report field accuracy, the invented-value rate, and how often a value is safely left as "not clear".

**How we measured it.** We wrote three small, made-up sets (no real patients) and labelled each one by hand from what each line says. A field is labelled empty when the text does not state it. `python eval/run_eval.py` (standard library only) runs the app's own parser and red-flag check on a set and prints every error. `tests/test_eval.py` reruns all three sets with `pytest` and fails if any number below changes.

| Set | Size | Role |
|---|---|---|
| `eval/dev/` | 43 lines (34 medicine lines), 32 red-flag sentences | Written while building the app; used to develop the rules |
| `eval/heldout/` (held-out v1) | 38 lines (30 medicine lines), 24 sentences | Held out for the first evaluation. We then looked at its errors and fixed rules, so it is **no longer held out**: it is now an error-analysis set |
| `eval/heldout_v2/` (**held-out v2**) | 38 lines (30 medicine lines, 150 fields), 24 sentences (14 with, 10 without a red flag) | Written, labelled and committed ([e7e9901](https://github.com/DAGSx19/taburcu-asistani/commit/e7e9901)) **before** any rule was changed. Run once before and once after the fixes; no rule was changed after seeing its results |

**Headline: held-out v2, before → after the fixes**

| Measure | Before | **After** |
|---|---|---|
| Unsafe medicine errors (wrong or invented value) | 23.3 per 100 medicine lines | **13.3 per 100** (4 of 30) |
| Invented values (a field filled although the text does not state it) | 8.3% (3 of 36) | **8.3%** (3 of 36) |
| Field accuracy (name, dose, frequency, duration, food) | 80.0% | **90.7%** |
| Lines with a field left "not clear" although the text states it (safe failure) | 36.7 per 100 | 16.7 per 100 |
| Lines with two medicines kept out of the plan | 3 of 3 | 3 of 3 |
| Missed red flags | 71.4 per 100 texts with one (sensitivity 28.6%) | **14.3 per 100** (sensitivity 85.7%, 12 of 14) |
| False red-flag alarms | 50.0 per 100 texts without one (specificity 50.0%) | **0 per 100** (specificity 100%, 10 of 10) |

**The sets the rules were fixed on, before → after.** These "after" numbers are optimistic, because the rules were fixed using these errors.

| | Dev before | Dev after | Held-out v1 before | Held-out v1 after |
|---|---|---|---|---|
| Unsafe errors per 100 medicine lines | 5.9 | 0 | 23.3 | 0 |
| Invented values | 0% | 0% | 0% | 0% |
| Field accuracy | 93.5% | 97.1% | 86.7% | 96.7% |
| Red-flag sensitivity / specificity | 72.2% / 64.3% | 100% / 100% | 64.3% / 60.0% | 100% / 90.0% |

**What changed** (each fix has a test in `tests/test_fixes.py`)

- **Food words.** The app now reads "yemeklerden sonra / önce", "öğle yemeğinden sonra", "yemeklerin ardından", "kahvaltıdan yarım saat önce" and "kahvaltıda". "Yemeklerden" is no longer read as "with a meal".
- **Conditions.** A medicine with a condition ("ağrı olursa", "olduğunda", "gerekirse") is now "when needed". A written "günde 3 kez" is then a maximum, not a schedule.
- **Weekly and similar schedules.** Weekly, every-other-day, weekdays-only and monthly schedules are now left "not clear"; they are never shown as daily.
- **Bedtime.** "akşam yatarken" now counts as one time.
- **Once a day.** "günde bir", "günde tek doz" and "günde 1 tablet" are read as once a day. "günde 2 tablet" is still not read as a frequency, because it could mean two tablets at once.
- **Names, doses and creams.**
  - The name skips unit and form words ("1 g", "nebül"), and `g` / `gr` are now dose units.
  - Creams and gels with a frequency are read as a medicine with an unclear dose.
  - "A 160 mg / B 5 mg" is kept out of the plan.
- **Red flags.** New synonyms and word forms: "nefesiniz daralırsa", "bilincinizde bulanıklık", "dışkınız … siyah", blood in urine, not passing urine, leg swelling, facial drooping, loss of vision, severe abdominal pain.
- **Negation, kept conservative.** A mention is set aside only when its own sentence says the symptom is absent, gone or past ("yoktu", "saptanmadı", "geriledi", "başvuran", "öyküsü") **and** that sentence gives no instruction ("acil", "112", "olursa" or any "-sa/-se" condition). Set-aside mentions are still listed under the warning box ("mentioned only as absent or in the past … if you have any of these now, call 112"). Trade-off: we accept some false alarms, such as "Kanama ve pıhtılaşma testleri normal", to avoid hiding a real warning.

**What the held-out v2 errors still are**

- **Unsafe** (4 lines):
  - Different doses at different times ("24 ünite sabah, 12 ünite akşam"; "sabah 2 tablet akşam 1 tablet") are shown as one list of doses without saying which goes when (2 lines).
  - "yemeklerden sonra ve yatarken" is shown as once a day.
  - "Kreon 25000 kapsül" takes 25000 as the dose.
- **Safe misses:**
  - "her gün" (every day), "nefes darlığında" (when short of breath) and "her yemekte" (with each meal) are not read.
  - A medicine line containing "kontrolde" is read as a follow-up line and shown as unreadable.
  - "öğlen yarım tablet" is read as a second medicine.
- **Missed red flags** (2): "kalbiniz çok hızlı atarsa" (racing heart) and "ameliyat yerinden kan gelirse" (bleeding from the wound).
- **Invented values.** Held-out v2 shows that the no-invention rule is not absolute: on new phrasings, 3 of 36 empty fields were filled. Every medicine card shows its source line, and the calendar still needs the user's confirmation.

**Limits of this evaluation**

- The texts are synthetic and short.
- One author wrote all sets, labelled them and wrote the fixes, with no second rater. That author knew held-out v2 while fixing the rules, so some knowledge may have leaked into the fixes, even though the fixes were taken from the dev and v1 errors.
- The sets are small, so the confidence intervals are wide. On held-out v2, sensitivity 12 of 14 is about 60–96%, and unsafe errors 4 of 30 is about 5–30 per 100.
- This is not clinical validation.

## Who benefits, and who could be harmed

**Who benefits**

- Patients and family caregivers who find a doctor's discharge summary hard to read: older people, people with low health literacy, and relatives who manage medicines for someone else.
- Patients' families abroad who do not read Turkish, through the English and German interface.
- Nurses and pharmacists, who could give a patient a printable chart and a list of open questions instead of explaining each line again.

**Who could be harmed, and how**

| Harm | What the app does about it |
|---|---|
| A misread line leads to a wrong dose or wrong timing (13.3 per 100 medicine lines on held-out v2, see Evaluation) | Every medicine shows the exact source line next to the plan. A value the text does not give is never filled in; it is shown in yellow as "not clear, ask your doctor or pharmacist". The calendar file can only be downloaded after ticking "I have checked the information". |
| False reassurance when no red flag is found, or when a real warning is wrongly treated as negated | The app says that not finding a warning sign "is not a guarantee", and it always shows the emergency number with "if you feel unwell, do not wait". A mention is only set aside when its sentence gives no instruction, and set-aside mentions are still shown with "if you have any of these now, call 112". |
| Over-alerting on negated symptoms, which causes worry or needless emergency visits | Clearly negated or past mentions ("göğüs ağrısı yoktu") are set aside and listed separately. Negation is handled conservatively, so some false alarms remain. |
| Excluding people whose summary is not in Turkish | The parsing rules only work on Turkish text; this is stated in the README and on the Enter summary page. |
| The digital divide: people without a device or confidence with apps | There is a printable chart, a read-aloud button and a large-text setting. It runs locally with no account. It still needs someone who can use a browser. |
| Relying on the app instead of asking a clinician | "This app is not medical advice. Make your decisions together with your doctor." is at the top and bottom of every page. The app adds no medical information and turns gaps into questions for the doctor. |
| Privacy | The text is not saved or sent anywhere; it stays in the open browser session. |

## Limitations

- The evaluation found unsafe errors on new phrasings that remain:
  - different doses at different times of day are listed together;
  - a strength without a unit ("Kreon 25000") is taken as the dose;
  - "yemeklerden sonra ve yatarken" is read as once a day.

  Weekly and every-other-day schedules are not modelled; they are left "not clear". The source line is always shown next to the plan, so the user can check every medicine.

- It is rule-based and expects each medicine on its own line. Detecting a line with several medicines relies on the word just before the second dose; if that word is on a small list of common words (e.g. "ve", "sabah"), it can be missed.
- Discharge summaries often do not write times, so many medicines will have no time; the user has to enter it.
- When specific weekdays are chosen, doses after midnight (e.g. "8 saatte bir" → 00:00) can shift by one day on Today and in the calendar.
- The medicine name must come before the dose (in `500 mg Parol` the name is not found and a warning is shown).
- Lines containing "kontrol" are read as follow-up information, not as medicines.
- The country table is small and hand-made; check the emergency number for your country before relying on it.
- The medicine name list is hand-made and not complete; it only helps with spelling.
- Read aloud depends on the voices installed in the browser / operating system; a browser without a Turkish or German voice may read with another voice.
- Nearest hospital / pharmacy needs an internet connection in the browser (the rest of the app does not).
- The red-flag check is keyword-based. Negation is handled only for clear cues in a sentence without an instruction, so some negated mentions still raise a warning (on purpose), and warning signs written in other words can be missed (for example "kalbiniz çok hızlı atarsa").

## With another month

- Fix the remaining held-out v2 errors, then measure on a **new** held-out set written by someone else:
  - doses per time of day ("24 ünite sabah, 12 ünite akşam");
  - strengths without a unit;
  - "her gün", "her yemekte";
  - "-de/-da" conditions such as "nefes darlığında";
  - medicine lines that mention "kontrol";
  - more red-flag phrasings.
- Get a second person (ideally a pharmacist) to label the sets, and measure agreement between the two.
- Test on real discharge summaries, with ethics approval and with personal details removed.
- Usability tests with older patients and family caregivers, and a pharmacist's check of the wording on every page.

## Attribution

We wrote all the code in this repository. Everything we did not write:

- **[Streamlit](https://streamlit.io)** (Apache 2.0): the web interface. **[pytest](https://pytest.org)** (MIT): the tests.
- **Atkinson Hyperlegible Next** typeface by the Braille Institute (SIL Open Font License 1.1, `static/OFL-AtkinsonHyperlegibleNext.txt`).
- **QR code algorithm.** `qr.py` is our own code, but its algorithm follows Project Nayuki's reference QR code generator (MIT licence).
- **Medicine names** in `medicines.py`: generic and brand names commonly seen in Turkey, typed by hand from general knowledge. It is not a copy of any database.
- **Country emergency numbers** in `countries.py`: typed by hand from public information. Check them before relying on them.
- **Screenshots and video.**
  - The screenshots were taken with [Playwright](https://playwright.dev) (Apache 2.0).
  - The GIF was made with [Pillow](https://python-pillow.org) (HPND).
  - The video was assembled with [FFmpeg](https://ffmpeg.org) (LGPL/GPL).
  - The video narration is an [ElevenLabs](https://elevenlabs.io) voice (Andrew), generated from our script.
  - These tools were used only to make the documentation; the app does not use them.
- **Datasets.** No external dataset is used. The sample summaries and the evaluation sets are made up by us.

## AI tools used

This project was built with **Claude (Anthropic)** as a coding assistant. It wrote and revised most of the code, tests, translations, evaluation sets and documentation, following our instructions and review. It also made the screenshots, GIF and demo video. The video narration voice is from **ElevenLabs**.

## License

[MIT](LICENSE) © 2026 DAGSx19
