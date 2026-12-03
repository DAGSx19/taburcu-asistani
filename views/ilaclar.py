"""Page: one sheet per medication, with editable times, days and weekdays."""
import streamlit as st

import ui
from parser import Medication
from schedule import parse_times_text, slot_for_time

FOODS = ["Not specified", "On an empty stomach", "After eating (on a full stomach)", "Before meals",
         "After meals", "With meals"]


def add_manual_med():
    plan = ui.get_plan()
    name = (st.session_state.get("new_name") or "").strip()
    times, err = parse_times_text(st.session_state.get("new_times"))
    if not name:
        st.session_state["add_msg"] = ("error", "Enter the name of the medicine.")
        return
    if err:
        st.session_state["add_msg"] = ("error", err)
        return
    plan["manual_count"] += 1
    food = st.session_state.get("new_food")
    med = Medication(
        raw_line="Medicine added by you (not in the discharge summary)",
        name=name,
        dose=(st.session_state.get("new_dose") or "").strip() or None,
        explicit_times=times or [],
        duration_days=st.session_state.get("new_days") or None,
        food=None if food == FOODS[0] else food,
        uid=f"m{plan['manual_count']}",
        source="manual",
    )
    med.duration_text = f"{med.duration_days} gün" if med.duration_days else None  # same form as parser output
    plan["meds"].append(med)
    for k in ("new_name", "new_dose", "new_times", "new_days"):
        st.session_state.pop(k, None)
    st.session_state["add_msg"] = ("success", f"{name} was added to your plan.")


def remove_manual_med(uid):
    plan = ui.get_plan()
    plan["meds"] = [m for m in plan["meds"] if m.uid != uid]


st.title("My medicines")

if ui.need_plan():
    plan = ui.get_plan()
    result = plan["result"]
    meds = ui.plan_meds()
    st.write("For each medicine we show, in plain language, what your summary says. If the text gives no "
             "time, we do not suggest one; you can enter the time your doctor told you.")

    unclear_count = sum(1 for m in meds if ui.unclear_labels(m))
    if unclear_count:
        st.warning(f"**{ui.UNCLEAR_MSG}** {unclear_count} medicine(s) have missing or unclear information. "
                   "They are marked in yellow below.", icon="⚠️")

    for med in meds:
        times, days, err = ui.med_schedule(med)
        unclear = ui.unclear_labels(med)
        with st.container(border=True, key=f"med_{med.uid}"):
            st.markdown(f'<div class="ta-medhead">{ui.esc(ui.med_label(med))}'
                        f'<span>{ui.esc(med.dose or "")}</span></div>', unsafe_allow_html=True)

            chips = "".join(f'<span class="ta-chip {slot_for_time(t)}">{ui.esc(t)}</span>' for t in times)
            if not chips:
                chips = "Taken as needed" if med.as_needed else "No time written in the text"
            if days:
                dur = (f"{days} day" + ("" if days == 1 else "s")) if days != med.duration_days \
                    else ui.esc(ui.duration_label(med.duration_text))
            elif med.duration_text:
                dur = ui.esc(ui.duration_label(med.duration_text)) + " (you can enter the number of days below for the calendar)"
            else:
                dur = "Duration unclear" if med.source == "manual" else ui.MISSING
            wd = ui.med_weekdays(med)
            day_text = "Every day" if len(wd) == 7 else ", ".join(ui.WEEKDAYS[d] for d in wd) or "No days selected"

            def fact(label, value, is_unclear=False):
                cls = ' class="unclear"' if is_unclear else ""
                return f"<dt>{label}</dt><dd{cls}>{value}</dd>"

            st.markdown(
                '<dl class="ta-facts">'
                + fact("Dose", ui.esc(med.dose or ui.MISSING), "dose" in med.unclear_fields)
                + fact("How often", ui.esc(ui.frequency_label(med)), "frequency" in med.unclear_fields)
                + fact("Times", chips, not times and not med.as_needed)
                + fact("Which days", ui.esc(day_text), not wd)
                + fact("How long", dur, not days)
                + fact("With food", ui.esc(ui.food_label(med.food) or ui.MISSING), "food" in med.unclear_fields)
                + "</dl>",
                unsafe_allow_html=True,
            )
            if unclear:
                st.warning(f"Not clear: {', '.join(unclear)}. {ui.UNCLEAR_MSG}", icon="⚠️")
            if ui.is_irregular_interval(med):
                st.warning(ui.IRREGULAR_MSG, icon="⚠️")
            if err:
                st.error(err)
            st.markdown(f'<p class="ta-source">Line in the summary: {ui.esc(med.raw_line)}</p>'
                        f'<p class="ta-note">{ui.DOCTOR_NOTE}</p>', unsafe_allow_html=True)

            with st.expander("Change times, days or duration"):
                tk, dk, wk = ui.times_key(med), ui.days_key(med), ui.weekdays_key(med)
                st.session_state.setdefault(tk, ", ".join(times) if not err else "")
                st.session_state.setdefault(dk, med.duration_days)
                st.session_state.setdefault(wk, list(med.weekdays))
                st.text_input("Times (separate with commas, example: 08:00, 20:00)",
                              key=ui.bind(tk, ""), on_change=ui.sync, args=(tk,),
                              placeholder="No time in the text; enter the time your doctor told you")
                st.multiselect("Which days", list(range(7)), format_func=lambda d: ui.WEEKDAYS[d],
                               key=ui.bind(wk, list(range(7))), on_change=ui.sync, args=(wk,))
                st.number_input("Number of days (for the calendar)", min_value=1, max_value=365, step=1,
                                key=ui.bind(dk, None), on_change=ui.sync, args=(dk,),
                                placeholder="Enter the number of days")
                if med.source == "manual":
                    st.button("Remove this medicine from the plan", key=f"rm_{med.uid}",
                              on_click=remove_manual_med, args=(med.uid,))

    st.subheader("Add a medicine")
    st.write("You can add a medicine your doctor told you about that is not in the summary. "
             "It is shown as \"Medicine added by you\" and is not saved anywhere.")
    with st.form("add_med", clear_on_submit=False, border=True):
        st.text_input("Medicine name", key="new_name")
        st.text_input("Dose (example: 500 mg, 1 tablet)", key="new_dose")
        st.text_input("Times (example: 08:00, 20:00)", key="new_times")
        st.number_input("Number of days", min_value=1, max_value=365, step=1, value=None, key="new_days",
                        placeholder="Leave empty if you do not know")
        st.selectbox("With food", FOODS, key="new_food")
        st.form_submit_button("Add medicine", on_click=add_manual_med)
    msg = st.session_state.pop("add_msg", None)
    if msg:
        getattr(st, msg[0])(msg[1])

    st.subheader("Follow-up")
    if result.control_date:
        st.markdown(f"Your follow-up appointment: **{ui.esc(ui.control_label(result))}**")
    elif result.control_text:
        st.markdown(f"Follow-up: **{ui.esc(ui.control_label(result))}**. Ask your doctor for the exact date.")
    else:
        st.warning(f"No follow-up date was found in the summary. {ui.UNCLEAR_MSG}", icon="⚠️")
