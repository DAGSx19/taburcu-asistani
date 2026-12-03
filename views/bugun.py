"""Page: today's doses, laid out like a pill organizer."""
from datetime import timedelta

import streamlit as st

import ui
from schedule import SLOTS, slot_for_time

day_order = ui.day_order
NO_DURATION = "Duration unclear"

st.title("What do I take today?")

if ui.need_plan():
    plan = ui.get_plan()

    day = st.date_input("Day", key=ui.bind("view_day", ui.today()), on_change=ui.sync,
                        args=("view_day",), format=ui.DATE_FORMAT)
    st.markdown(f"### {ui.fmt_date(day)}")
    offset = (day - ui.start_date()).days

    doses, no_time, finished = ui.doses_for_day(day)

    if offset < 0:
        st.info(f"You start your medicines on {ui.fmt_date(ui.start_date(), weekday=False)}. "
                "You can change the start date on the \"Enter summary\" page.")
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
                f'<div class="ta-next" role="status"><small>{heading}</small>'
                f'<strong>{ui.esc(nxt["time"])} &nbsp; {ui.esc(ui.med_label(med))} '
                f'{ui.esc(med.dose or "")}</strong><em>{ui.esc(extra)}</em></div>',
                unsafe_allow_html=True,
            )
        else:
            st.success("You have marked all medicines for this day as taken.")
        st.progress(taken / len(doses), text=f"You have taken {taken} of {len(doses)} doses")

        # Two rows of two compartments, read left to right: morning to night.
        cells = [c for _ in range(2) for c in st.columns(2)]
        for cell, (slot, label) in zip(cells, SLOTS):
            slot_doses = [d for d in doses if slot_for_time(d["time"]) == slot]
            with cell.container(key=f"slot_{slot}"):
                st.markdown(f'<div class="ta-lid"><b>{ui.SLOT_ICONS[slot]} {label}</b>'
                            f'<span>{len(slot_doses)} dose(s)</span></div>', unsafe_allow_html=True)
                if not slot_doses:
                    st.markdown('<p class="ta-empty">No medicines at this time of day.</p>', unsafe_allow_html=True)
                for d in slot_doses:
                    med = d["med"]
                    detail = ", ".join([med.dose or "Dose unclear", *([ui.food_label(med.food).lower()] if med.food else [])])
                    tag = "" if d["days"] else f'<span class="ta-tag">{NO_DURATION}</span>'
                    st.markdown(
                        f'<p class="ta-dose"><span class="t">{ui.esc(d["time"])}</span>'
                        f'<span class="n">{ui.esc(ui.med_label(med))}</span>{tag}'
                        f'<span class="d">{ui.esc(detail)}</span></p>',
                        unsafe_allow_html=True,
                    )
                    st.checkbox("Taken", key=ui.bind(d["key"], False), on_change=ui.sync, args=(d["key"],))
        st.caption("These marks are kept only while this browser is open and are not saved anywhere. "
                   + ui.DOCTOR_NOTE)
    else:
        st.info("No medicine with a known time on this day.")

    if any(not d["days"] for d in doses):
        st.caption(f"\"{NO_DURATION}\": the text does not say for how many days to take it. Ask your doctor "
                   "how long to continue; you can enter the number of days on the My medicines page.")
    if no_time:
        names = ", ".join(ui.med_label(m) + ("" if ui.med_schedule(m)[1] else f" ({NO_DURATION.lower()})")
                          for m in no_time)
        st.warning(f"**Medicines without a known time:** {names}\n\n{ui.UNCLEAR_MSG}", icon="⚠️")
        st.page_link(ui.PAGES["ilaclar"], label="See details", icon="💊")
    if finished:
        st.caption("Medicines whose course has ended: " + ", ".join(ui.med_label(m) for m in finished))

    st.subheader("Day-by-day plan")
    st.write("Which medicine to take at what time over the next 7 days, starting from the day you chose:")
    rows = []
    for n in range(7):
        d = day + timedelta(days=n)
        d_doses, d_no_time, _ = ui.doses_for_day(d)
        by_med = {}
        for x in d_doses:
            by_med.setdefault(ui.med_label(x["med"]), []).append(x["time"])
        parts = [f"{name} ({', '.join(ts)})" for name, ts in by_med.items()]
        parts += [f"{ui.med_label(m)} (time unknown)" for m in d_no_time]
        rows.append({"Day": ui.fmt_date(d), "Medicines": "; ".join(parts) or "No medicines"})
    st.table(rows)
