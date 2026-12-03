"""Page: export reminders as a calendar file (.ics), after the user confirms the data."""
import hashlib

import streamlit as st

from i18n import t

import ui
from ics_export import build_ics, can_export

ALARMS = {"At the dose time": 0, "10 minutes before": 10, "30 minutes before": 30}

st.title(t("Set up reminders"))
st.write(t("Add your plan to the calendar on your phone or computer. "
         "Your calendar will remind you at each dose time. No internet or account needed."))

if ui.need_plan():
    plan = ui.get_plan()
    result = plan["result"]

    items, no_time, no_days, irregular, no_weekday, problems = [], [], [], [], [], []
    for med in ui.plan_meds():
        times, days, err = ui.med_schedule(med)
        label = ui.med_label(med)
        weekdays = ui.med_weekdays(med)
        item = {"name": med.name, "dose": med.dose, "food": ui.food_label(med.food), "times": times, "days": days,
                "weekdays": weekdays, "interval_hours": med.interval_hours, "label": label, "med": med}
        if err:
            problems.append(f"{label}: {err}")
        elif not can_export(item):
            irregular.append(label)
        elif not times:
            no_time.append(label)
        elif not days:
            no_days.append(label)
        elif not weekdays:
            no_weekday.append(label)
        else:
            items.append(item)

    st.markdown(t(f"Start date: **{ui.fmt_date(ui.start_date())}**"))
    st.page_link(ui.PAGES["ozet"], label=t("Change the start date"), icon="📝")

    choice = st.radio(t("When should the reminder appear?"), list(ALARMS),
                      key=ui.bind("alarm", "At the dose time", per_lang=True), on_change=ui.sync, args=("alarm",),
                      horizontal=True, format_func=t)

    # What is left out, and why.
    if no_time:
        st.info(t("**Time unknown, not added to the calendar:** " + ", ".join(no_time)
                + ". The text gives no time. You can enter the time your doctor told you on the My medicines page."))
    if no_days:
        st.info(t("**Number of days unknown, not added to the calendar:** " + ", ".join(no_days)
                + ". You can enter the number of days on the My medicines page."))
    if no_weekday:
        st.info(t("**No days selected, not added to the calendar:** " + ", ".join(no_weekday)))
    for label in irregular:
        st.warning(t(f"**{label}:** {ui.IRREGULAR_MSG}"), icon="⚠️")
    if no_time or no_days or no_weekday:
        st.page_link(ui.PAGES["ilaclar"], label=t("Go to My medicines"), icon="💊")
    if result.control_text and not result.control_date:
        st.warning(t("The follow-up date was not added to the calendar. Ask your doctor for the date. "
                   f"(The summary says: {ui.control_label(result)})"), icon="⚠️")
    for p in problems:
        st.error(t(p))

    if items or result.control_date:
        st.subheader(t("What will be added to the calendar"))
        st.write(t("Before downloading, compare each item with the original line in the summary."))
        lines = []
        for it in items:
            med = it["med"]
            day_text = t("every day") if len(it["weekdays"]) == 7 else ", ".join(ui.weekday_name(d) for d in it["weekdays"])
            days_text = t(f"{it['days']} day" + ("" if it["days"] == 1 else "s"))
            lines.append(
                f"<li><b>{ui.esc(it['label'])}</b>, {ui.esc(med.dose or t('dose unclear'))}, "
                f"{ui.esc(t(ui.frequency_label(med)).lower())}: {ui.esc(day_text)} "
                f"{ui.esc(', '.join(it['times']))}, {days_text}"
                + "<br>" + ui.source_html(med.raw_line, "Source:", tag="span") + "</li>"
            )
        if result.control_date:
            lines.append(f"<li><b>Follow-up appointment</b>: {ui.fmt_date(result.control_date)}"
                         f'<br><span class="ta-source">Source: follow-up line</span></li>')
        st.markdown(t(f'<ul class="ta-confirm">{"".join(lines)}</ul>'), unsafe_allow_html=True)

        # The confirmation belongs to exactly this content: any change (new plan,
        # edited times, added medication) gives a new key, so the box is unticked again.
        fingerprint = repr([(it["label"], it["dose"], it["times"], it["days"], it["weekdays"])
                            for it in items]) + repr(result.control_date)
        confirm_key = f"confirm_{plan['id']}_{hashlib.sha1(fingerprint.encode()).hexdigest()[:10]}"
        confirmed = st.checkbox(t("I have checked the information"), key=ui.bind(confirm_key, False),
                                on_change=ui.sync, args=(confirm_key,))

        ics = build_ics([{k: v for k, v in it.items() if k != "med"} for it in items],
                        ui.start_date(), result.control_date, alarm_minutes=ALARMS[choice])
        st.download_button(t("📅 Download calendar"), data=ics.encode("utf-8"), file_name="discharge_plan.ics",
                           mime="text/calendar", type="primary", disabled=bool(problems) or not confirmed)
        if not confirmed:
            st.caption(t("To download, first tick \"I have checked the information\"."))
        with st.expander(t("How do I add the downloaded file to my calendar?")):
            st.markdown(
                t("- **Android phone:** Tap the downloaded file, open it with Google Calendar and tap **Add**.\n"
                "- **iPhone:** Tap the file and choose **Add All**.\n"
                "- **Computer (Outlook, Google Calendar):** Use the calendar's **Import** option and choose the file.")
            )
    else:
        st.write(t("There is no medicine with a time that can be added to the calendar."))
