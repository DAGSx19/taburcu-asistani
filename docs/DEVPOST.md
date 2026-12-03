# Devpost description (ready to paste)

**Discharge Assistant (Taburcu Asistanı):** turns a Turkish hospital discharge summary into a medicine plan a patient can follow, and never guesses what the text does not say.

> This app is not medical advice. Make your decisions together with your doctor.

## The problem and who has it

In Türkiye, a patient leaving hospital gets a discharge summary ("epikriz") written by a doctor, for doctors. It uses short forms like `2x1` and `tok karnına`, durations in days, and warning signs buried in a paragraph. At home, the patient has to work out what to take, at what time, for how long, and which symptoms mean "go back now". That patient is often older and on several medicines, or it is a family member who manages their medicines.

## What it does

The user pastes the summary and presses **Create plan**. The app then shows:

- **Today**: a pill-organizer view with morning, midday, evening and night compartments. It shows the next medicine and a box to tick when each dose is taken.
- **My medicines**: one plain-language card per medicine, showing the exact source line from the summary. Anything the text leaves unclear is shown in yellow: "not clear in the text, ask your doctor or pharmacist".
- **Reminders**: a calendar file for the phone. It can only be downloaded after the user ticks "I have checked the information".
- **Print & share**: a printable chart, a list of questions for the doctor built from the gaps in the text, a QR code, and read aloud.
- **Emergency**: the warning signs found in the text, a one-tap emergency number (112 in Türkiye), family contacts, and links to the nearest hospital and pharmacy.
- **Languages**: English, Turkish and German interface. A large-text setting and a typeface designed for low-vision readers.

## Method

The app is rule-based, on purpose. It uses no language model, no external API, no login and no database. The text is not saved anywhere.

1. Each line is read with regular expressions written for Turkish. They find:
   - doses (`500 mg`, `2 puf`);
   - frequency (`günde 2 kez`, `2x1`, `8 saatte bir`, `sabah-akşam`, `gerektiğinde`);
   - written clock times, duration, relation to food, and the follow-up date.

   The medicine name is the word before the dose.
2. Missing or contradictory values are **never guessed**. They stay empty and are flagged.
3. A line that seems to hold two medicines is kept out of the plan.
4. Every line ends up somewhere: in the plan, as "could not be read" with a reason, or as other text.
5. Clock times are only taken from what the text says: a written time, a single time of day, or an interval that divides 24 hours.
6. Red flags are found with a keyword list that handles Turkish upper and lower case. Clearly negated or past mentions, in a sentence that gives no instruction, are set aside.

Built with Python and Streamlit. There are 134 automated tests.

## Evaluation

**Metric.** We count errors that would put a wrong instruction into a patient's plan:

- **unsafe medicine errors**: a wrong or invented value, per 100 medicine lines;
- **missed red flags**: per 100 texts that tell the patient to seek urgent care;
- **false alarms**: per 100 texts that do not.

**How we measured it.** We made up three sets (no real patients) and labelled them by hand from what each line says:

- a **development set**: 34 medicine lines and 32 red-flag sentences;
- a **first held-out set**, used once and then turned into an error-analysis set;
- a **held-out set v2**: 30 medicine lines (150 fields), 3 two-medicine lines, 5 other lines and 24 red-flag sentences. It was committed to the repository before any rule was changed, run once before and once after the fixes, and never used to change a rule.

`python eval/run_eval.py` reproduces every number, and a test fails if any of them changes.

**Held-out v2, before → after our fixes:**

- **Unsafe medicine errors: 23.3 → 13.3 per 100 medicine lines.**
- Field accuracy: 80.0% → 90.7%.
- **Missed red flags: 71.4 → 14.3 per 100 texts with one**, which is a sensitivity of 28.6% → 85.7%.
- False alarms: 50 → 0 per 100 texts without one, which is a specificity of 50% → 100%.
- **Invented values: 8.3% of empty fields, before and after** (3 of 36).

**What we fixed:**

- food phrasings ("yemeklerden sonra", "kahvaltıdan önce");
- conditional "as needed" doses;
- weekly schedules, which are now never shown as daily;
- bedtime counted as one time;
- name, dose and cream lines;
- "A / B" two-medicine lines;
- red-flag synonyms;
- conservative negation. A mention such as "göğüs ağrısı yoktu" is set aside only when its sentence gives no instruction. It is still listed under the warning box.

**What remains:**

- lines with different doses at different times are shown as one dose list;
- a strength without a unit is taken as the dose;
- some phrasings are missed: "her gün", "nefes darlığında", "kalbiniz çok hızlı atarsa".

The 3 invented values show that "never guesses" holds on the sets we built the rules on, but not always on new phrasings. The source line next to every medicine, and the confirmation needed before the calendar download, are the safety net.

**Limits.**

- The data is synthetic and small: sensitivity 12 of 14 has a 95% interval of about 60–96%.
- One author wrote all the sets, the labels and the fixes, with no second rater, and knew v2 while fixing the rules.
- This is not clinical validation.

## Who benefits, and who could be harmed

**Who benefits.**

- Patients and family caregivers who find discharge summaries hard to read, especially older people and people with low health literacy.
- Relatives abroad who do not read Turkish.
- Nurses and pharmacists, who can hand over a chart and a question list.

**Who could be harmed, and the safeguards in the app.**

- **A wrong dose or timing from a misread line** (13.3 per 100 medicine lines on held-out v2). The source line is shown next to every medicine. Unclear values are left empty and flagged. The calendar needs the user's confirmation.
- **False reassurance when no red flag is found.** The app says that not finding one "is not a guarantee", and it always shows the emergency number.
- **Needless worry from negated symptoms, or a real warning hidden by mistake.** Negation is conservative: a mention is only set aside when its sentence gives no instruction, and it is still listed with "if you have any of these now, call 112".
- **People whose summary is not in Turkish.** They are excluded: the parsing rules only read Turkish.
- **People with no device or little digital confidence.** A printable chart and read aloud help, but someone still needs a browser.
- **Relying on the app instead of asking a clinician.** "Not medical advice" is on every page, and the gaps in the text become questions for the doctor.

## Limitations

- The app is rule-based and expects one medicine per line.
- Weekly, every-other-day and weekday-only schedules are not modelled.
- Red-flag negation is rule-based and deliberately cautious.
- Reading discharge summaries only works in Turkish.
- The country table and the medicine name list are small and typed by hand.
- It has not been tested on real discharge summaries or with real patients.

## With another month

- Fix the remaining v2 errors: doses per time of day, strengths without a unit, "her gün", "-de/-da" conditions.
- Measure on a new held-out set written by someone else, with two raters.
- Then evaluate on real summaries, with ethics approval and personal details removed, labelled by pharmacists.
- Usability tests with older patients and caregivers.

## Attribution and AI tools

- **Libraries and assets:**
  - Streamlit (Apache 2.0) and pytest (MIT);
  - the Atkinson Hyperlegible Next typeface by the Braille Institute (SIL OFL 1.1);
  - the QR code algorithm follows Project Nayuki's reference generator (MIT).
- **Data:** the medicine names and emergency numbers were typed by hand. No external dataset is used; all sample and test texts are made up.
- **Documentation tools:** the screenshots and video were made with Playwright, Pillow and FFmpeg. The video narration is an ElevenLabs voice.
- **AI disclosure:** built with Claude (Anthropic) as a coding assistant. It wrote and revised most of the code, tests, translations, evaluation sets and documentation, following our instructions and review, and made the screenshots and video.
- **License:** MIT.

**Links:** [Repository](https://github.com/DAGSx19/taburcu-asistani) · Demo video: `docs/demo_video.mp4` in the repository
