"""Taburcu Asistanı entry point. Runs fully local; input is never saved or logged."""
import streamlit as st

import countries
import i18n
import music
import ui
from i18n import t

# The interface language is decided first, so every text below is drawn in it.
i18n.LANG = i18n.lang_for(st.session_state.get("lang", "auto"),
                          st.session_state.get("country", countries.DEFAULT))

st.set_page_config(page_title=t("Discharge Assistant"), page_icon="💊", layout="centered")

pages = {
    "ozet": st.Page("views/ozet.py", title=t("Enter summary"), icon="📝", default=True, url_path="summary"),
    "bugun": st.Page("views/bugun.py", title=t("Today"), icon="☀️", url_path="today"),
    "ilaclar": st.Page("views/ilaclar.py", title=t("My medicines"), icon="💊", url_path="medicines"),
    "hatirlatici": st.Page("views/hatirlatici.py", title=t("Reminders"), icon="⏰", url_path="reminders"),
    "paylas": st.Page("views/paylas.py", title=t("Print & share"), icon="🖨️", url_path="share"),
    "acil": st.Page("views/acil.py", title=t("Emergency"), icon="🚨", url_path="emergency"),
}
ui.PAGES.update(pages)
nav = st.navigation(list(pages.values()), position="top")

# On phones Streamlit folds the top menu away; show the pages as plain buttons instead.
with st.container(key="mobnav", horizontal=True):
    for page in pages.values():
        st.page_link(page, label=t(page.title), icon=page.icon)

ui.disclaimer()


@st.cache_data(show_spinner=False)
def calm_music() -> bytes:
    return music.make_calm_wav()


with st.container(key="topbar", horizontal=True, horizontal_alignment="right", vertical_alignment="center"):
    c = ui.country()
    st.markdown(t(f'<span class="ta-topinfo"><span class="long">Emergency number in {ui.esc(t(c.name))}:</span>'
                  f'<span class="short">🚨</span> <b>{ui.esc(c.emergency)}</b></span>'),
                unsafe_allow_html=True)
    with st.popover(t("Settings"), icon="⚙️"):
        large = st.toggle(t("Large text"), key=ui.bind("large_text", False),
                          on_change=ui.sync, args=("large_text",))
        st.selectbox(t("Country (sets the emergency number)"), [c.code for c in countries.COUNTRIES],
                     format_func=lambda code: f"{t(countries.get(code).name)} ({countries.get(code).emergency})",
                     key=ui.bind("country", countries.DEFAULT, per_lang=True), on_change=ui.sync, args=("country",))
        st.selectbox(t("Language"), ["auto", *i18n.LANGS],
                     format_func=lambda code: t("Automatic (from country)") if code == "auto" else i18n.LANGS[code],
                     key=ui.bind("lang", "auto", per_lang=True), on_change=ui.sync, args=("lang",))
        play = st.toggle(t("Relaxing music"), key=ui.bind("music", False), on_change=ui.sync, args=("music",),
                         help=t("A calm sound made by the app itself. Nothing is downloaded."))
        st.caption(t("Settings are kept only while this browser tab is open."))
ui.inject_css(large)
if play:
    with st.container(key="musicbar"):
        st.audio(calm_music(), format="audio/wav", loop=True, autoplay=True)

plan = ui.get_plan()
if plan and plan["red_flags"] and nav.url_path != "emergency":
    st.markdown(t('<div class="ta-strip-sos" role="alert">🚨 Your summary mentions emergency warning signs.</div>'),
                unsafe_allow_html=True)
    st.page_link(pages["acil"], label=t("See what to do"), icon="🚨")

nav.run()

st.divider()
ui.disclaimer()
