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
| `redflags.py` | Looks for red-flag phrases, handling Turkish upper/lower case correctly (İ→i, I→ı). |
| `ics_export.py` | RFC 5545 calendar (Europe/Istanbul, CRLF, 75-octet line folding, text escaping). One repeating event with a reminder for each dose time. |
| `countries.py` | Built-in country table: emergency numbers, calling codes and phone number lengths; turns a typed phone number into an international `tel:` link. |
| `.streamlit/config.toml` | Colour theme and typeface; usage statistics and the first-run e-mail prompt are off; the app is served on this computer only. |
| `samples/` | 3 made-up Turkish discharge summaries; `samples/en/` has their English translations |
| `tests/` | pytest tests (parsing, times, red flags, .ics, countries, QR code, translations, all pages in English, Turkish and German) |

### Deliberate safety rules

- If a line has conflicting frequencies (e.g. `2x1` and `günde 3 kez`), the frequency is treated as unclear.
- Ambiguous doses such as `ya da`, `veya` or `1-2 tablet` leave the dose empty.
- Lab values such as `mg/dl` or `mmHg` are not mistaken for medicines.
- Times are never derived from a frequency; intervals that do not divide 24 (5, 7 hours...) are never exported to the calendar.
- A line with more than one medicine is not added to the plan; it is listed among the unreadable lines.
- The calendar cannot be downloaded until the user ticks "I have checked the information".
- Durations in months such as `3 ay` are not converted to days (months differ in length); the user enters the number of days for the calendar.

## Known limitations

- It is rule-based and expects each medicine on its own line. Detecting a line with several medicines relies on the word just before the second dose; if that word is on a small list of common words (e.g. "ve", "sabah"), it can be missed.
- Discharge summaries often do not write times, so many medicines will have no time; the user has to enter it.
- When specific weekdays are chosen, doses after midnight (e.g. "8 saatte bir" → 00:00) can shift by one day on Today and in the calendar.
- The medicine name must come before the dose (in `500 mg Parol` the name is not found and a warning is shown).
- Lines containing "kontrol" are read as follow-up information, not as medicines.
- The country table is small and hand-made; check the emergency number for your country before relying on it.
- The medicine name list is hand-made and not complete; it only helps with spelling.
- Read aloud depends on the voices installed in the browser / operating system; a browser without a Turkish or German voice may read with another voice.
- Nearest hospital / pharmacy needs an internet connection in the browser (the rest of the app does not).
- The red-flag check is keyword-based and does not understand negation ("göğüs ağrısı yok", no chest pain), so it errs on the side of caution.
