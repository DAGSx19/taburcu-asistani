"""Page: paste the discharge summary and build the plan."""
import streamlit as st

from i18n import t

import i18n
import ui
from parser import MAX_INPUT_CHARS, parse_discharge
from redflags import red_flag_mentions

SAMPLES = {
    "Sample 1: Normal discharge summary": "1_normal.txt",
    "Sample 2: Dose / frequency unclear": "2_doz_net_degil.txt",
    "Sample 3: Contains red flags": "3_kirmizi_bayrak.txt",
}
OWN_TEXT = "I will paste my own text"


def load_sample():
    ui.sync("sample")
    choice = st.session_state["sample"]
    text = ""
    if choice in SAMPLES:
        try:
            text = (ui.APP_DIR / "samples" / SAMPLES[choice]).read_text(encoding="utf-8")
        except OSError:
            text = ""
    ui.set_value("doc_text", text)


def build_plan():
    ui.sync("doc_text")  # widget value is newest, whatever the callback order
    st.session_state.pop("unreadable", None)
    st.session_state.pop("other_lines", None)
    text = st.session_state.get("doc_text") or ""
    if not text.strip():
        st.session_state["plan_msg"] = ("warning", "Please paste your discharge summary or choose a sample.")
        return
    try:
        result = parse_discharge(text)
    except Exception:  # never crash the demo
        st.session_state["plan_msg"] = ("error", "Something went wrong while reading the text. Check the text and try again.")
        return
    st.session_state["unreadable"] = result.unreadable_lines
    st.session_state["other_lines"] = result.other_lines
    if not result.medications:
        st.session_state.pop("plan", None)
        st.session_state["plan_msg"] = (
            "warning",
            "No medicine information was found in the text. Write each medicine on its own line, "
            "for example (in Turkish): Parol 500 mg günde 3 kez tok karnına, 5 gün "
            "(Parol 500 mg 3 times a day after eating, 5 days)",
        )
        return
    old = ui.get_plan()
    for n, med in enumerate(result.medications):
        med.uid = f"t{n}"
    st.session_state["plan"] = {
        "id": (old["id"] + 1) if old else 1,
        "result": result,
        "meds": list(result.medications),
        "manual_count": 0,
        "red_flags": red_flag_mentions(text)[0],
        "red_flags_set_aside": red_flag_mentions(text)[1],
        "text": text,
    }
    note = f" The text was too long; only the first {MAX_INPUT_CHARS} characters were read." if len(text) > MAX_INPUT_CHARS else ""
    skipped = len(result.unreadable_lines)
    skipped_note = f" {skipped} line(s) could not be read; they are listed below." if skipped else ""
    st.session_state["plan_msg"] = (
        "success", f"Your plan is ready: {len(result.medications)} medicine(s) found.{skipped_note}{note}")


st.title(t("Turn your discharge summary into a simple plan"))
st.write(
    t("Paste the discharge summary your doctor wrote (in Turkish) below. The app only reads this text: "
    "it adds no new information and never guesses an unclear dose. Your text is not saved anywhere.")
)

st.subheader(t("1. Paste the text"))
st.selectbox(t("You can also choose a ready-made sample to try"), [OWN_TEXT, *SAMPLES],
             key=ui.bind("sample", OWN_TEXT, per_lang=True), on_change=load_sample, format_func=t)
_sample = st.session_state.get("sample")
_translated = _sample in SAMPLES and i18n.LANG != "tr"
st.text_area(t("Discharge summary (original, in Turkish)") if _translated else t("Discharge summary"), key=ui.bind("doc_text", ""), on_change=ui.sync, args=("doc_text",),
             height=280, placeholder=t("Example (in Turkish): Metformin 1000 mg günde 2 kez yemekten sonra, 30 gün\n(Metformin 1000 mg twice a day after meals, 30 days)"))
if _translated:
    st.caption(t("The box above keeps the Turkish original because the app reads Turkish discharge summaries."))
    try:
        _tx = (ui.APP_DIR / "samples" / i18n.LANG / SAMPLES[_sample]).read_text(encoding="utf-8")
    except OSError:
        _tx = ""
    with st.container(border=True, key="sample_translation"):
        st.markdown(f'<h4 class="ta-h4">{ui.esc(t("Translation of the sample"))}</h4>'
                    '<div class="ta-translation">' + ui.esc(_tx).replace("\n", "<br>") + "</div>",
                    unsafe_allow_html=True)

st.subheader(t("2. Choose the date you start your medicines"))
st.date_input(t("Start date"), key=ui.bind("start_date", ui.today()), on_change=ui.sync,
              args=("start_date",), format=ui.DATE_FORMAT)

st.subheader(t("3. Create the plan"))
st.button(t("Create plan"), type="primary", on_click=build_plan)

msg = st.session_state.pop("plan_msg", None)
if msg:
    getattr(st, msg[0])(t(msg[1]))

unreadable = st.session_state.get("unreadable") or []
other_lines = st.session_state.get("other_lines") or []

plan = ui.get_plan()
if plan:
    if plan["text"] != st.session_state.get("doc_text"):
        st.info(t("The text has changed. Press \"Create plan\" again to update your plan."))
    if plan["red_flags"]:
        ui.sos_box(plan["red_flags"])
    ui.set_aside_note(plan)
    st.write(t("What would you like to do next?"))
    c1, c2, c3 = st.columns(3)
    c1.page_link(ui.PAGES["bugun"], label=t("What do I take today?"), icon="☀️")
    c2.page_link(ui.PAGES["ilaclar"], label=t("List of my medicines"), icon="💊")
    c3.page_link(ui.PAGES["hatirlatici"], label=t("Set up reminders"), icon="⏰")

if unreadable:
    st.subheader(t("These lines could not be read"))
    st.write(t("These lines were not added to the plan. If they contain medicine information, ask your doctor "
             "or pharmacist, or rewrite the line in Turkish like \"Parol 500 mg günde 3 kez tok karnına, 5 gün\" "
             "(Parol 500 mg 3 times a day after eating, 5 days)."))
    with st.container(border=True, key="unreadable_box"):
        for u in unreadable:
            st.markdown(ui.source_html(u.line) + t(f'<p class="ta-unread-reason">{ui.esc(u.reason)}</p>'),
                        unsafe_allow_html=True)

if other_lines:
    with st.expander(t(f"Other lines in your summary ({len(other_lines)}), not medicine instructions")):
        st.write(t("These lines (titles, notes, diagnosis) do not look like medicine instructions, so they "
                 "are not part of the plan. Check them yourself; if one of them is a medicine, write it on "
                 "its own line with its dose and how often to take it."))
        for line in other_lines:
            st.markdown(ui.source_html(line), unsafe_allow_html=True)
