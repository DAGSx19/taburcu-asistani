"""Page: printable chart, questions for the doctor, QR code to share, read aloud."""
import streamlit as st

from i18n import t

import qr
import share
import ui
from schedule import SLOTS

st.title(t("Print and share"))

if ui.need_plan():
    plan = ui.get_plan()
    rows = ui.plan_rows()
    qs = ui.questions()
    follow_up = ui.control_label(plan["result"])
    text = share.plan_text(rows, follow_up, ui.DISCLAIMER)

    st.subheader(t("Questions for my doctor"))
    st.write(t("These questions come from the information that is missing or unclear in your summary. "
             "Take them to your doctor or pharmacist."))
    if qs:
        st.markdown(t('<ol class="ta-questions">' + "".join(f"<li>{ui.esc(q)}</li>" for q in qs) + "</ol>"),
                    unsafe_allow_html=True)
    else:
        st.success(t("No unclear information was found. You can still ask your doctor anything you want."))

    st.subheader(t("Printable medicine chart"))
    st.write(t("One page with every medicine by part of the day, a column to tick, and the questions above. "
             "Open the file and press Print."))
    chart = share.printable_html(rows, qs, follow_up, "My medicine chart", ui.DISCLAIMER,
                                 [f"{ui.SLOT_ICONS[k]} {t(label)}" for k, label in SLOTS])
    st.download_button(t("Download the chart to print"), chart.encode("utf-8"), file_name="medicine_chart.html",
                       mime="text/html", icon="🖨️", type="primary")

    st.subheader(t("Share with a family member"))
    st.write(t("A relative can scan this code with a phone camera to see your plan as text. "
             "The code is drawn on this device; nothing is uploaded."))
    try:
        svg = qr.to_svg(qr.encode(text), scale=5)
        st.markdown(t(f'<div class="ta-qr">{svg}</div>'), unsafe_allow_html=True)
    except ValueError:
        st.warning(t("The plan is too long for one QR code. Use the printable chart instead."))
    with st.expander(t("Text inside the code")):
        st.code(text, language=None)

    st.subheader(t("Listen to the plan"))
    st.write(t("Your browser reads the plan aloud with its own voice. Nothing is sent anywhere."))
    ui.read_aloud(text)
