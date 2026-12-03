"""Page: today's doses, laid out like a pill organizer."""
from datetime import timedelta

import streamlit as st

from i18n import t

import i18n
import share
import ui
from schedule import SLOTS, slot_for_time

day_order = ui.day_order
NO_DURATION = "Duration unclear"

st.title(t("What do I take today?"))

if ui.need_plan():
    plan = ui.get_plan()

    day = st.date_input(t("Day"), key=ui.bind("view_day", ui.today()), on_change=ui.sync,
                        args=("view_day",), format=ui.DATE_FORMAT)
    st.markdown(t(f"### {ui.fmt_date(day)}"))
    offset = (day - ui.start_date()).days

    doses, no_time, finished = ui.doses_for_day(day)

    if offset < 0:
        st.info(t(f"You start your medicines on {ui.fmt_date(ui.start_date(), weekday=False)}. "
                "You can change the start date on the \"Enter summary\" page."))
    elif doses:
        taken = sum(bool(st.session_state.get(d["key"])) for d in doses)
        upcoming = [d for d in doses if not st.session_state.get(d["key"])]
        if day == ui.today():
            now = day_order(ui.now_hhmm())
            later = [d for d in upcoming if day_order(d["time"]) >= now]
            upcoming = later or upcoming
        if upcoming:
            nxt = upcoming[0]
            late = day == ui.today() and day_order(nxt["time"]) < day_order(ui.now_hhmm())
            heading = "Time has passed, not marked yet" if late else "Next medicine"
            med = nxt["med"]
            extra = ui.food_label(med.food) or ""
            st.markdown(
                t(f'<div class="ta-next" role="status"><small>{heading}</small>'
                f'<strong>{ui.esc(nxt["time"])} &nbsp; {ui.esc(ui.med_label(med))} '
                f'{ui.esc(med.dose or "")}</strong><em>{ui.esc(extra)}</em></div>'),
                unsafe_allow_html=True,
            )
        else:
            st.success(t("You have marked all medicines for this day as taken."))
        st.progress(taken / len(doses), text=t(f"You have taken {taken} of {len(doses)} doses"))
        spoken = [f"{d['time']}: {ui.med_label(d['med'])} {d['med'].dose or ''}".strip() for d in doses]
        ui.read_aloud(f"{ui.fmt_date(day)}. " + ". ".join(spoken) + ". " + t(ui.DISCLAIMER))

        # Two rows of two compartments, read left to right: morning to night.
        cells = [c for _ in range(2) for c in st.columns(2)]
        for cell, (slot, label) in zip(cells, SLOTS):
            slot_doses = [d for d in doses if slot_for_time(d["time"]) == slot]
            with cell.container(key=f"slot_{slot}"):
                st.markdown(t(f'<div class="ta-lid"><b>{ui.SLOT_ICONS[slot]} {label}</b>'
                            f'<span>{len(slot_doses)} dose(s)</span></div>'), unsafe_allow_html=True)
                if not slot_doses:
                    st.markdown(t('<p class="ta-empty">No medicines at this time of day.</p>'), unsafe_allow_html=True)
                for d in slot_doses:
                    med = d["med"]
                    food = t(ui.food_label(med.food)) if med.food else None
                    if food and i18n.LANG == "en":
                        food = food.lower()
                    detail = ", ".join([med.dose or t("Dose unclear"), *([food] if food else [])])
                    tag = "" if d["days"] else f'<span class="ta-tag">{NO_DURATION}</span>'
                    st.markdown(
                        t(f'<p class="ta-dose"><span class="t">{ui.esc(d["time"])}</span>'
                        f'<span class="n">{ui.esc(ui.med_label(med))}</span>{tag}'
                        f'<span class="d">{ui.esc(detail)}</span></p>'),
                        unsafe_allow_html=True,
                    )
                    st.checkbox(t("Taken"), key=ui.bind(d["key"], False), on_change=ui.sync, args=(d["key"],))
        st.caption(t("These marks are kept only while this browser is open and are not saved anywhere. "
                   + ui.DOCTOR_NOTE))
    else:
        st.info(t("No medicine with a known time on this day."))

    if any(not d["days"] for d in doses):
        st.caption(t(f"\"{NO_DURATION}\": the text does not say for how many days to take it. Ask your doctor "
                   "how long to continue; you can enter the number of days on the My medicines page."))
    if no_time:
        names = ", ".join(ui.med_label(m) + ("" if ui.med_schedule(m)[1] else f" ({NO_DURATION.lower()})")
                          for m in no_time)
        st.warning(t(f"**Medicines without a known time:** {names}\n\n{ui.UNCLEAR_MSG}"), icon="⚠️")
        st.page_link(ui.PAGES["ilaclar"], label=t("See details"), icon="💊")
    if finished:
        st.caption(t("Medicines whose course has ended: " + ", ".join(ui.med_label(m) for m in finished)))

    st.subheader(t("Day-by-day plan"))
    st.write(t("Which medicine to take at what time over the next 7 days, starting from the day you chose:"))
    rows = []
    for n in range(7):
        d = day + timedelta(days=n)
        d_doses, d_no_time, _ = ui.doses_for_day(d)
        by_med = {}
        for x in d_doses:
            by_med.setdefault(ui.med_label(x["med"]), []).append(x["time"])
        parts = [f"{name} ({', '.join(ts)})" for name, ts in by_med.items()]
        parts += [t(f"{ui.med_label(m)} (time unknown)") for m in d_no_time]
        rows.append({t("Day"): ui.fmt_date(d), t("Medicines"): "; ".join(parts) or t("No medicines")})
    st.table(rows)

    st.subheader(t("Eating and daily life"))
    food_notes = [(ui.med_label(m), ui.food_label(m.food)) for m in ui.plan_meds() if m.food]
    diet = share.diet_lines(st.session_state.get("other_lines") or [])
    if food_notes or diet:
        st.write(t("What your summary says:"))
        items = [f"<li><b>{ui.esc(n)}</b>: {ui.esc(f)}</li>" for n, f in food_notes]
        items += [f"<li>{ui.esc(line)}</li>" for line in diet]
        st.markdown(t("<ul>" + "".join(items) + "</ul>"), unsafe_allow_html=True)
    else:
        st.write(t("Your summary does not mention food or diet. Ask your doctor whether you should follow a diet."))
    with st.expander(t("General tips (not medical advice)")):
        st.caption(t("General tips for everyone, not about your illness or medicines. "
                   "Follow your doctor's diet instructions first."))
        st.markdown("\n".join(f"- {t(tip)}" for tip in share.GENERAL_TIPS))

