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
6. Red flags are found with a keyword list that handles Turkish upper and lower case.

Built with Python and Streamlit. There are 117 automated tests.

## Evaluation

**Metric.** We count errors that would put a wrong instruction into a patient's plan:

- **unsafe medicine errors**: a wrong or invented value, per 100 medicine lines;
- **missed red flags**: per 100 texts that tell the patient to seek urgent care;
- **false alarms**: per 100 texts that do not.

**How we measured it.** We made up two test sets (no real patients) and labelled them by hand from what each line says.

- The **development set** has 34 medicine lines and 32 red-flag sentences. It was written while building the app.
- The **held-out test set** has 30 medicine lines (150 fields), 3 two-medicine lines, 5 other lines and 24 red-flag sentences. It was written and labelled after the rules were frozen, in a more varied style. No rule was changed after seeing its results.
- `python eval/run_eval.py` reproduces every number, and a test fails if any of them changes.

**Held-out results** (development set in brackets):

- **Unsafe medicine errors: 23.3 per 100 medicine lines** (5.9).
- **Invented values: 0 of 37 fields the text does not state** (0 of 43). The app never filled in a value that was not in the text.
- Field accuracy: 86.7% (93.5%).
- **Missed red flags: 35.7 per 100 texts with one**, which is a sensitivity of 64.3% (72.2%).
- False alarms: 40.0 per 100 texts without one, which is a specificity of 60.0% (64.3%).

The drop from development to held-out is the honest finding: the rules work on phrasings they were written for and break on new ones. The errors are:

- "yemeklerden sonra" is read as "with a meal";
- conditional "as needed" instructions are read as fixed doses;
- "akşam yatarken" is read as two doses;
- a name is taken from a unit word;
- one "A / B" two-medicine line was missed;
- red flags were missed because they used words outside the keyword list;
- false alarms came from negated symptoms ("bilinç kaybı olmadı").

**Limits.** The data is synthetic and small, so the confidence intervals are wide: 9 of 14 gives about 39–84%. One author wrote and labelled the sets, with no second rater. This is not clinical validation.

## Who benefits, and who could be harmed

**Who benefits.**

- Patients and family caregivers who find discharge summaries hard to read, especially older people and people with low health literacy.
- Relatives abroad who do not read Turkish.
- Nurses and pharmacists, who can hand over a chart and a question list.

**Who could be harmed, and the safeguards in the app.**

- **A wrong dose or timing from a misread line.** The source line is shown next to every medicine. Unclear values are never filled in. The calendar needs the user's confirmation.
- **False reassurance when no red flag is found.** The app says that not finding one "is not a guarantee", and it always shows the emergency number.
- **Needless worry from negated symptoms.** The matched words are shown so the reader sees the context. This is a known limitation.
- **People whose summary is not in Turkish.** They are excluded: the parsing rules only read Turkish.
- **People with no device or little digital confidence.** A printable chart and read aloud help, but someone still needs a browser.
- **Relying on the app instead of asking a clinician.** "Not medical advice" is on every page, and the gaps in the text become questions for the doctor.

## Limitations

- The app is rule-based and expects one medicine per line.
- Weekly, every-other-day and weekday-only schedules are not modelled.
- It does not understand negation in red flags.
- Reading discharge summaries only works in Turkish.
- The country table and the medicine name list are small and typed by hand.
- It has not been tested on real discharge summaries or with real patients.

## With another month

- Fix the held-out errors, then measure again on a new held-out set:
  - separate "yemeklerden" from "yemekle";
  - read "olursa / olduğunda" as "when needed";
  - read "akşam yatarken" as one time;
  - split lines on "/";
  - support weekly schedules.
- Handle negation and more red-flag phrasings.
- Evaluate on real summaries with ethics approval and personal details removed, labelled by two pharmacists.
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
