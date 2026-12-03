"""Page: red-flag keyword result, 112, and the user's own emergency contacts (session only)."""
import re

import streamlit as st

import ui

NOT_FOUND_MSG = "None of the listed warning-sign words were found in this text. This is not a guarantee."
ALWAYS_112 = "If you feel unwell, do not wait: call 112 or go to the nearest emergency department."
PHONE_RE = re.compile(r"^\+?[\d\s()-]{3,20}$")


def add_contact():
    name = (st.session_state.get("contact_name") or "").strip()
    phone = (st.session_state.get("contact_phone") or "").strip()
    digits = re.sub(r"\D", "", phone)
    if not name:
        st.session_state["contact_msg"] = ("error", "Enter the person's name.")
        return
    if not PHONE_RE.match(phone) or not (3 <= len(digits) <= 15):
        st.session_state["contact_msg"] = ("error", "The phone number is not valid. Example: 0555 000 00 00")
        return
    st.session_state.setdefault("contacts", []).append({"name": name, "phone": phone})
    st.session_state["contact_name"] = ""
    st.session_state["contact_phone"] = ""


def remove_contact(n):
    st.session_state["contacts"].pop(n)


st.title("Emergency")

plan = ui.get_plan()
if plan and plan["red_flags"]:
    ui.sos_box(plan["red_flags"])
elif plan:
    st.info(NOT_FOUND_MSG)
    st.markdown(f'<div class="ta-sos" role="alert"><strong>🚨 {ALWAYS_112}</strong></div>',
                unsafe_allow_html=True)
else:
    st.write("When you enter your discharge summary, any listed warning-sign words it mentions will be shown here.")
    st.markdown(f'<div class="ta-sos" role="alert"><strong>🚨 {ALWAYS_112}</strong></div>',
                unsafe_allow_html=True)
st.write("")
st.link_button("📞 Call 112", "tel:112", type="primary")
st.caption("If your device cannot make calls, dial 112 by hand.")

st.subheader("My family and contacts")
st.write("Add family members or people close to you whom you want to call in an emergency. "
         "Numbers are kept only while this browser is open and are not saved anywhere.")
for n, c in enumerate(st.session_state.get("contacts", [])):
    col1, col2 = st.columns([3, 1])
    tel = "tel:" + re.sub(r"[^\d+]", "", c["phone"])
    col1.link_button(f"📞 {c['name']}: {c['phone']}", tel)
    col2.button("Delete", key=f"del_contact_{n}", on_click=remove_contact, args=(n,))
with st.form("contact_form", border=True):
    st.text_input("Name (example: My daughter Ayşe)", key="contact_name")
    st.text_input("Phone number", key="contact_phone", placeholder="0555 000 00 00")
    st.form_submit_button("Add number", on_click=add_contact)
msg = st.session_state.pop("contact_msg", None)
if msg:
    getattr(st, msg[0])(msg[1])
