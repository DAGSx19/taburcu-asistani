"""Page: one sheet per medication, with editable times, days and weekdays."""
import streamlit as st

from i18n import t

import i18n
import ui
from medicines import FORMS as MED_FORMS, MEDICINE_NAMES
from parser import Medication, medicine_form
from schedule import SLOTS, course_info, parse_times_text, slot_for_time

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
    food = st.session_state.get(f"new_food_{i18n.LANG}")
    med = Medication(
        raw_line="Medicine added by you (not in the discharge summary)",
        name=name,
        dose=(st.session_state.get("new_dose") or "").strip() or None,
        explicit_times=times or [],
        duration_days=st.session_state.get("new_days") or None,
        food=None if food == FOODS[0] else food,
        form=None if st.session_state.get(f"new_form_{i18n.LANG}") in (None, MED_FORMS[0]) else st.session_state.get(f"new_form_{i18n.LANG}"),
        uid=f"m{plan['manual_count']}",
        source="manual",
    )
    med.duration_text = f"{med.duration_days} gün" if med.duration_days else None  # same form as parser output
    plan["meds"].append(med)
    for k in ("new_name", "new_dose", "new_times", "new_days", f"new_form_{i18n.LANG}", f"new_food_{i18n.LANG}"):
        st.session_state.pop(k, None)
    st.session_state["add_msg"] = ("success", f"{name} was added to your plan.")


def remove_manual_med(uid):
    plan = ui.get_plan()
    plan["meds"] = [m for m in plan["meds"] if m.uid != uid]


st.title(t("My medicines"))

if ui.need_plan():
    plan = ui.get_plan()
    result = plan["result"]
    meds = ui.plan_meds()
    st.write(t("For each medicine we show, in plain language, what your summary says. If the text gives no "
             "time, we do not suggest one; you can enter the time your doctor told you."))

    today = ui.today()
    unclear_count = sum(1 for m in meds if ui.unclear_labels(m))
    doses_today, no_time_today, _ = ui.doses_for_day(today)
    follow_up = (ui.fmt_date(result.control_date, weekday=False) if result.control_date
                 else ui.control_label(result))
    stats = [
        (str(len(meds)), "medicine" if len(meds) == 1 else "medicines", ""),
        (str(len(doses_today)), "timed doses today", ""),
        (str(unclear_count), "need attention", " warn" if unclear_count else ""),
        (ui.esc(follow_up or "Not clear"), "follow-up visit", "" if follow_up else " warn"),
    ]
    st.markdown(t('<div class="ta-stats">' + "".join(
        f'<div class="ta-stat{cls}"><b>{v}</b><span>{label}</span></div>' for v, label, cls in stats)
        + "</div>"), unsafe_allow_html=True)
    if unclear_count:
        st.warning(t(f"**{ui.UNCLEAR_MSG}** {unclear_count} medicine(s) have missing or unclear information. "
                   "They are marked in yellow below."), icon="⚠️")

    # A daily grid: which medicine in which part of the day, using only the times we know.
    rows = []
    for med in meds:
        times, _days, err = ui.med_schedule(med)
        cells = []
        for key, _label in SLOTS:
            ts = [t for t in times if slot_for_time(t) == key] if not err else []
            cells.append("<td>" + "".join(f'<span class="ta-chip {key}">{ui.esc(t)}</span>' for t in ts) + "</td>")
        if not times or err:
            note = "As needed" if med.as_needed else "No time in the text"
            cells = [f'<td colspan="4" class="ta-grid-none">{note}</td>']
        rows.append(f'<tr><th scope="row">{ui.esc(ui.med_label(med))}</th>{"".join(cells)}</tr>')
    head = "".join(f"<th scope=\"col\" title=\"{label}\">{ui.SLOT_ICONS[k]} <span class=\"ta-slotname\">{label}</span></th>" for k, label in SLOTS)
    st.markdown(t('<h3 class="ta-h3">Your day at a glance</h3>'
                f'<div class="ta-gridwrap"><table class="ta-grid"><thead><tr><th></th>{head}</tr></thead>'
                f'<tbody>{"".join(rows)}</tbody></table></div>'), unsafe_allow_html=True)

    st.markdown(t('<h3 class="ta-h3">Medicine details</h3>'), unsafe_allow_html=True)
    show = st.segmented_control(t("Show"), ["All medicines", "Needs attention"],
                                key=ui.bind("med_filter", "All medicines", per_lang=True), on_change=ui.sync, format_func=t,
                                args=("med_filter",)) or "All medicines"
    shown = [m for m in meds if show == "All medicines" or ui.unclear_labels(m) or ui.is_irregular_interval(m)]
    if not shown:
        st.success(t("No medicine needs attention. Still check every detail with your doctor."))

    def fact(label, value, is_unclear=False):
        cls = ' class="unclear"' if is_unclear else ""
        return f"<dt>{label}</dt><dd{cls}>{value}</dd>"

    for med in shown:
        times, days, err = ui.med_schedule(med)
        unclear = ui.unclear_labels(med)
        course = course_info(ui.start_date(), today, days, med.duration_text)
        with st.container(border=True, key=f"med_{med.uid}"):
            badges = ['<span class="ta-badge src">'
                      + ("Added by you" if med.source == "manual" else "From your summary") + "</span>"]
            if unclear:
                badges.append(f'<span class="ta-badge warn">{len(unclear)} unclear</span>')
            else:
                badges.append('<span class="ta-badge ok">Details complete</span>')
            state_text = {"active": f"Day {course['day']} of {course['total']}", "upcoming": "Not started yet",
                          "finished": "Course finished", "ongoing": "Ongoing", "unknown": ""}[course["state"]]
            if state_text:
                badges.append(f'<span class="ta-badge course {course["state"]}">{state_text}</span>')
            st.markdown(t(f'<div class="ta-medhead">{ui.esc(ui.med_label(med))}'
                        f'<span>{ui.esc(med.dose or "")}</span></div>'
                        f'<div class="ta-badges">{"".join(badges)}</div>'), unsafe_allow_html=True)

            chips = "".join(f'<span class="ta-chip {slot_for_time(t)}">{ui.esc(t)}</span>' for t in times)
            if not chips:
                chips = "Taken as needed" if med.as_needed else "No time written in the text"
            wd = ui.med_weekdays(med)
            day_text = t("Every day") if len(wd) == 7 else ", ".join(ui.weekday_name(d) for d in wd) or t("No days selected")
            per_day = (f"{len(times)} dose" + ("" if len(times) == 1 else "s") + " a day") if times and not err else None
            form = med.form or medicine_form(med.raw_line)

            left, right = st.columns([3, 2], gap="medium")
            with left:
                st.markdown(
                    t('<h4 class="ta-h4">How to take</h4><dl class="ta-facts">'
                    + fact("Dose", ui.esc(med.dose or ui.MISSING), "dose" in med.unclear_fields)
                    + fact("Form", ui.esc(form or "Not stated in the text"))
                    + fact("How often", ui.esc(ui.frequency_label(med))
                           + (f' <small>({per_day})</small>' if per_day and med.interval_hours else ""),
                           "frequency" in med.unclear_fields)
                    + fact("Times", chips, not times and not med.as_needed)
                    + fact("Which days", ui.esc(day_text), not wd)
                    + fact("With food", ui.esc(ui.food_label(med.food) or ui.MISSING), "food" in med.unclear_fields)
                    + "</dl>"),
                    unsafe_allow_html=True,
                )
            with right:
                if days:
                    how_long = f"{days} day" + ("" if days == 1 else "s")
                elif med.duration_text:
                    how_long = ui.esc(ui.duration_label(med.duration_text))
                else:
                    how_long = "Duration unclear" if med.source == "manual" else ui.MISSING
                rows_c = fact("How long", how_long, not days and course["state"] != "ongoing")
                rows_c += fact("First day", ui.esc(ui.fmt_date(course["start"], weekday=False)))
                if course["end"]:
                    rows_c += fact("Last day", ui.esc(ui.fmt_date(course["end"], weekday=False)))
                elif course["state"] == "ongoing":
                    rows_c += fact("Last day", "No end date written")
                else:
                    rows_c += fact("Last day", ui.MISSING, True)
                st.markdown(t(f'<h4 class="ta-h4">Course</h4><dl class="ta-facts course">{rows_c}</dl>'),
                            unsafe_allow_html=True)
                if course["state"] == "active":
                    st.progress(course["day"] / course["total"],
                                text=t(f"{course['left']} day" + ("" if course["left"] == 1 else "s")
                                + " left, including today"))
                elif course["state"] == "upcoming":
                    st.caption(t(f"Starts on {ui.fmt_date(course['start'])}."))
                elif course["state"] == "finished":
                    st.caption(t("The written number of days is over. Ask your doctor before stopping or continuing."))

            if unclear:
                st.warning(t(f"Not clear: {', '.join(unclear)}. {ui.UNCLEAR_MSG}"), icon="⚠️")
            if ui.is_irregular_interval(med):
                st.warning(t(ui.IRREGULAR_MSG), icon="⚠️")
            if err:
                st.error(t(err))
            st.markdown(t(ui.source_html(med.raw_line, "Line in the summary:") if med.source != "manual"
                          else f'<p class="ta-source">{ui.esc(med.raw_line)}</p>')
                        + t(f'<p class="ta-note">{ui.DOCTOR_NOTE}</p>'), unsafe_allow_html=True)

            with st.expander(t("Change times, days or duration")):
                tk, dk, wk = ui.times_key(med), ui.days_key(med), ui.weekdays_key(med)
                st.session_state.setdefault(tk, ", ".join(times) if not err else "")
                st.session_state.setdefault(dk, med.duration_days)
                st.session_state.setdefault(wk, list(med.weekdays))
                st.text_input(t("Times (separate with commas, example: 08:00, 20:00)"),
                              key=ui.bind(tk, ""), on_change=ui.sync, args=(tk,),
                              placeholder=t("No time in the text; enter the time your doctor told you"))
                st.multiselect(t("Which days"), list(range(7)), format_func=ui.weekday_name,
                               key=ui.bind(wk, list(range(7))), on_change=ui.sync, args=(wk,))
                st.number_input(t("Number of days (for the calendar)"), min_value=1, max_value=365, step=1,
                                key=ui.bind(dk, None), on_change=ui.sync, args=(dk,),
                                placeholder=t("Enter the number of days"))
                if med.source == "manual":
                    st.button(t("Remove this medicine from the plan"), key=f"rm_{med.uid}",
                              on_click=remove_manual_med, args=(med.uid,))

    st.subheader(t("Add a medicine"))
    st.write(t("You can add a medicine your doctor told you about that is not in the summary. "
             "It is shown as \"Medicine added by you\" and is not saved anywhere."))
    with st.form("add_med", clear_on_submit=False, border=True):
        st.selectbox(t(f"Medicine name (search {len(MEDICINE_NAMES)} names, or type your own)"), MEDICINE_NAMES,
                     index=None, key="new_name", accept_new_options=True,
                     placeholder=t("Start typing, for example Parol"))
        st.caption(t("The list only helps with spelling. It is not a recommendation and holds no dose information."))
        st.selectbox(t("Form"), MED_FORMS, key=f"new_form_{i18n.LANG}", format_func=t)
        st.text_input(t("Dose (example: 500 mg, 1 tablet)"), key="new_dose")
        st.text_input(t("Times (example: 08:00, 20:00)"), key="new_times")
        st.number_input(t("Number of days"), min_value=1, max_value=365, step=1, value=None, key="new_days",
                        placeholder=t("Leave empty if you do not know"))
        st.selectbox(t("With food"), FOODS, key=f"new_food_{i18n.LANG}", format_func=t)
        st.form_submit_button(t("Add medicine"), on_click=add_manual_med)
    msg = st.session_state.pop("add_msg", None)
    if msg:
        getattr(st, msg[0])(t(msg[1]))

    st.subheader(t("Follow-up"))
    if result.control_date:
        st.markdown(t(f"Your follow-up appointment: **{ui.esc(ui.control_label(result))}**"))
    elif result.control_text:
        st.markdown(t(f"Follow-up: **{ui.esc(ui.control_label(result))}**. Ask your doctor for the exact date."))
    else:
        st.warning(t(f"No follow-up date was found in the summary. {ui.UNCLEAR_MSG}"), icon="⚠️")
