"""Taburcu Asistanı entry point. Runs fully local; input is never saved or logged."""
import streamlit as st

import countries
import ui

st.set_page_config(page_title="Discharge Assistant", page_icon="💊", layout="centered")

pages = {
    "ozet": st.Page("views/ozet.py", title="Enter summary", icon="📝", default=True, url_path="summary"),
    "bugun": st.Page("views/bugun.py", title="Today", icon="☀️", url_path="today"),
    "ilaclar": st.Page("views/ilaclar.py", title="My medicines", icon="💊", url_path="medicines"),
    "hatirlatici": st.Page("views/hatirlatici.py", title="Reminders", icon="⏰", url_path="reminders"),
    "acil": st.Page("views/acil.py", title="Emergency", icon="🚨", url_path="emergency"),
}
ui.PAGES.update(pages)
nav = st.navigation(list(pages.values()), position="top")

# On phones Streamlit folds the top menu away; show the pages as plain buttons instead.
with st.container(key="mobnav", horizontal=True):
    for page in pages.values():
        st.page_link(page, label=page.title, icon=page.icon)

ui.disclaimer()
col_text, col_country = st.columns([1, 1])
large = col_text.toggle("Large text", key=ui.bind("large_text", False),
                        on_change=ui.sync, args=("large_text",))
col_country.selectbox("Country (sets the emergency number)", [c.code for c in countries.COUNTRIES],
                      format_func=lambda code: f"{countries.get(code).name} ({countries.get(code).emergency})",
                      key=ui.bind("country", countries.DEFAULT), on_change=ui.sync, args=("country",))
ui.inject_css(large)

plan = ui.get_plan()
if plan and plan["red_flags"] and nav.title != "Emergency":
    st.markdown('<div class="ta-strip-sos" role="alert">🚨 Your summary mentions emergency warning signs.</div>',
                unsafe_allow_html=True)
    st.page_link(pages["acil"], label="See what to do", icon="🚨")

nav.run()

st.divider()
ui.disclaimer()
