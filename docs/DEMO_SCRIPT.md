# Discharge Assistant: 3-minute demo script for the jury

> **This app is not medical advice. Make your decisions together with your doctor.**
> Keep this sentence on screen: it is shown at the top and bottom of every page.

## Before you start (not timed)

- Start the app: `streamlit run app.py --server.headless true --server.port 8501` and open http://localhost:8501.
- ⚙️ Settings (top right) → Language → **English**. Leave Country on **Türkiye** (emergency number 112).
- Open `samples/1_normal.txt` in a text editor and copy its whole text, ready to paste.
- Use a wide browser window. Turn the sound on if you want to use Read aloud.
- Use only the made-up samples. Do not type real names or phone numbers.

Spoken text is about 410 words in total, which fits 3 minutes at a normal pace.

**Note on "never guesses".** This is the app's design rule. The evaluation (README, Evaluation) found that, on text the rules had not seen, a few values were still filled in: 1 of 29 empty fields on the newest held-out set. If a judge asks, say: "it is built not to guess, and when we measured on new text we found a few cases; we report them, and every medicine shows its source line so the patient can check."

---

## 0:00–0:20 The problem

**Click path:** stay on **Enter summary** (empty text box).

**Say:**
"When patients leave hospital in Türkiye, they get a discharge summary written by a doctor, for doctors: short forms like 2x1, 'tok karnına', durations in days, all on one page. At home, the patient and the family often do not know what to take, at what time, for how long, or which symptoms mean they should go back now. Our app turns that text into a simple plan, without adding anything."

**If something fails:** if the app is not loaded yet, say this part while it starts.

## 0:20–1:20 Sample 1: from text to a daily plan

**Click path:**
1. Click into the **Discharge summary** box and paste the text of Sample 1.
2. Click **Create plan**. Point at "Your plan is ready: 4 medicine(s) found."
3. Click **☀️ Today** in the top menu. Point at the **Next medicine** box and the four compartments: Morning, Midday, Evening, Night.
4. Tick **Taken** under the first dose. Point at "You have taken 1 of 9 doses".
5. Click **💊 My medicines**. Scroll to the Augmentin card and point at the **Source:** line.
6. Click **⏰ Reminders**. Point at the **I have checked the information** checkbox and the note under the greyed-out download button.

**Say:**
"This is Sample 1, a normal summary. I paste it and press Create plan. The app found four medicines.
The Today page looks like a pill organizer: morning, midday, evening and night, and the next medicine is shown on top. When I take a dose, I tick it, and the counter moves: one of nine.
On My medicines, each medicine has a card in plain language, and every card shows the exact source line from the summary, so the patient or a family member can check it against the paper.
Reminders turns the plan into a calendar file for the phone. But it cannot be downloaded until the user ticks 'I have checked the information'. The calendar is only as good as the text, so a person must confirm it first."

**If something fails:** if pasting does not work, choose **Sample 1: Normal discharge summary** from the "ready-made sample" dropdown. If the app scrolls oddly, use the top menu instead of the buttons under Create plan.

## 1:20–2:10 Sample 2: nothing is invented

**Click path:**
1. Click **📝 Enter summary**, choose **Sample 2: Dose / frequency unclear** from the dropdown, click **Create plan**.
2. Click **💊 My medicines**. Point at the yellow box ("This information is not clear in the text…"), then at the Ramipril and Lasix rows marked "No time in the text" under **Your day at a glance**. Scroll to the Coumadin card and point at its yellow "Not clear" line.
3. Click **🖨️ Print & share**. Point at **Questions for my doctor**.

**Say:**
"Sample 2 is harder, and this is where the app is careful. Ramipril has a dose but does not say how often. Lasix says morning and evening, but gives no clock time. Coumadin says half or one tablet, depending on the INR result.
The app does not guess any of these and does not invent times. It marks them in yellow and says: this information is not clear in the text, ask your doctor or pharmacist.
On Print and share, those same gaps become a numbered list of questions the patient can take to the next visit."

**If something fails:** if Print & share is slow, skip it and show only the yellow box. Skip **Read aloud** if the speech is slow.

## 2:10–2:40 Sample 3: red flags

**Click path:**
1. Click **📝 Enter summary**, choose **Sample 3: Contains red flags**, click **Create plan**. Point at the red emergency box.
2. Click **🚨 Emergency**. Point at the list of warning signs and the **📞 Call 112** button (do not press it).
3. Scroll to **My family and contacts**. Point at the label "Phone number (Türkiye, +90)". If you add a contact, use only `Test` and `+905550000000`.

**Say:**
"Sample 3 mentions warning signs like chest pain, palpitations and loss of consciousness. The app finds these words and shows them in red on the Emergency page, with a one-tap 112 button.
The family can add their own numbers here. They are saved in the +90 format, so the call button works on a phone."

**If something fails:** if the red box does not appear, check that Sample 3 is selected and press Create plan again. Do not press Call 112 during the demo.

## 2:40–3:00 Safety and close

**Click path:** scroll to the bottom of any page and point at "This app is not medical advice."

**Say:**
"Three rules guide the app: it never guesses an unclear dose or time, it uses no external API, and it stores nothing; the text stays in the open browser only.
This app is not medical advice; decisions stay with the doctor.
Next, we want to test it with pharmacists and with more discharge summary formats. Thank you."

**If something fails:** if time is short, say only the three rules and the not-medical-advice sentence.
