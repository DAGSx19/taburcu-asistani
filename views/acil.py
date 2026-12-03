"""Page: red-flag keyword result, the country's emergency number, and the user's own
emergency contacts (session only)."""
import streamlit as st

from i18n import t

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


st.title(t("Emergency"))
country = ui.country()

plan = ui.get_plan()
if plan and plan["red_flags"]:
    ui.sos_box(plan["red_flags"])
elif plan:
    st.info(t(NOT_FOUND_MSG))
    st.markdown(t(f'<div class="ta-sos" role="alert"><strong>🚨 {ui.esc(always_call(country.emergency))}</strong></div>'),
                unsafe_allow_html=True)
else:
    st.write(t("When you enter your discharge summary, any listed warning-sign words it mentions will be shown here."))
    st.markdown(t(f'<div class="ta-sos" role="alert"><strong>🚨 {ui.esc(always_call(country.emergency))}</strong></div>'),
                unsafe_allow_html=True)
ui.set_aside_note(plan)
st.write(t(""))
st.link_button(t(f"📞 Call {country.emergency}"), f"tel:{country.emergency}", type="primary")
extra = f" Other emergency numbers in {country.name}: {country.also}." if country.also else ""
st.caption(t(f"Emergency number for {country.name}: {country.emergency}.{extra} "
           f"If your device cannot make calls, dial {country.emergency} by hand. "
           "You can change the country at the top of the page."))

st.subheader(t("Nearest hospital and pharmacy"))
st.write(t("These buttons open a map search in your browser or maps app. The app itself sends nothing; "
         "the map may ask to use your location."))
cols = st.columns(2)
for col, (label, url) in zip(cols, countries.nearby_links(country)):
    col.link_button(t(label), url)

st.subheader(t("My family and contacts"))
st.write(t(f"Add family members or people close to you whom you want to call in an emergency. "
         f"Numbers are read as {country.name} numbers ({country.dial}) unless you start them with +. "
         "They are kept only while this browser is open and are not saved anywhere."))
for n, c in enumerate(st.session_state.get("contacts", [])):
    col1, col2 = st.columns([3, 1])
    col1.link_button(t(f"📞 {c['name']}: {c['tel']}"), "tel:" + c["tel"])
    col2.button(t("Delete"), key=f"del_contact_{n}", on_click=remove_contact, args=(n,))
with st.form("contact_form", border=True):
    st.text_input(t("Name (example: My daughter)"), key="contact_name")
    st.text_input(t(f"Phone number ({country.name}, {country.dial})"), key="contact_phone",
                  placeholder=t(country.example))
    st.form_submit_button(t("Add number"), on_click=add_contact)
msg = st.session_state.pop("contact_msg", None)
if msg:
    getattr(st, msg[0])(t(msg[1]))
