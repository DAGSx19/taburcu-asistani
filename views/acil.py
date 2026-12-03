"""Page: red-flag keyword result, the country's emergency number, and the user's own
emergency contacts (session only)."""
import streamlit as st

import countries
import ui

NOT_FOUND_MSG = "None of the listed warning-sign words were found in this text. This is not a guarantee."


def always_call(number: str) -> str:
    return f"If you feel unwell, do not wait: call {number} or go to the nearest emergency department."


def add_contact():
    name = (st.session_state.get("contact_name") or "").strip()
    raw = (st.session_state.get("contact_phone") or "").strip()
    if not name:
        st.session_state["contact_msg"] = ("error", "Enter the person's name.")
        return
    e164, err = countries.normalize_phone(raw, ui.country())
    if err:
        st.session_state["contact_msg"] = ("error", err)
        return
    st.session_state.setdefault("contacts", []).append({"name": name, "phone": raw, "tel": e164})
    st.session_state["contact_name"] = ""
    st.session_state["contact_phone"] = ""


def remove_contact(n):
    st.session_state["contacts"].pop(n)


st.title("Emergency")
country = ui.country()

plan = ui.get_plan()
if plan and plan["red_flags"]:
    ui.sos_box(plan["red_flags"])
elif plan:
    st.info(NOT_FOUND_MSG)
    st.markdown(f'<div class="ta-sos" role="alert"><strong>🚨 {ui.esc(always_call(country.emergency))}</strong></div>',
                unsafe_allow_html=True)
else:
    st.write("When you enter your discharge summary, any listed warning-sign words it mentions will be shown here.")
    st.markdown(f'<div class="ta-sos" role="alert"><strong>🚨 {ui.esc(always_call(country.emergency))}</strong></div>',
                unsafe_allow_html=True)
st.write("")
st.link_button(f"📞 Call {country.emergency}", f"tel:{country.emergency}", type="primary")
extra = f" Other emergency numbers in {country.name}: {country.also}." if country.also else ""
st.caption(f"Emergency number for {country.name}: {country.emergency}.{extra} "
           f"If your device cannot make calls, dial {country.emergency} by hand. "
           "You can change the country at the top of the page.")

st.subheader("My family and contacts")
st.write(f"Add family members or people close to you whom you want to call in an emergency. "
         f"Numbers are read as {country.name} numbers ({country.dial}) unless you start them with +. "
         "They are kept only while this browser is open and are not saved anywhere.")
for n, c in enumerate(st.session_state.get("contacts", [])):
    col1, col2 = st.columns([3, 1])
    col1.link_button(f"📞 {c['name']}: {c['tel']}", "tel:" + c["tel"])
    col2.button("Delete", key=f"del_contact_{n}", on_click=remove_contact, args=(n,))
with st.form("contact_form", border=True):
    st.text_input("Name (example: My daughter)", key="contact_name")
    st.text_input(f"Phone number ({country.name}, {country.dial})", key="contact_phone",
                  placeholder=country.example)
    st.form_submit_button("Add number", on_click=add_contact)
msg = st.session_state.pop("contact_msg", None)
if msg:
    getattr(st, msg[0])(msg[1])
