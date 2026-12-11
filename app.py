"""
Golden Hour - Stage 1: the emergency screen.

No AI and no internet needed. The user picks a language, answers one question,
and sees fixed advice for their situation.

Run with:  streamlit run app.py
"""

import streamlit as st

from emergency_advice import ADVICE, LANGUAGES, UI_TEXT

st.set_page_config(page_title="Golden Hour", layout="centered")

# st.session_state is Streamlit's memory between clicks.
# Every click re-runs this whole file from the top, so anything we must
# remember (which button was pressed) has to live in session_state.
if "situation" not in st.session_state:
    st.session_state.situation = None

# 1. Language choice (Marathi first: that is who this is built for).
language = st.radio("भाषा / Language", LANGUAGES, horizontal=True)
text = UI_TEXT[language]

st.title(text["app_title"])
st.caption(text["subtitle"])

# 2. Danger line is always visible, before anything else.
st.error(text["danger"])

# 3. The one question, with three big buttons.
st.subheader(text["question"])

col1, col2, col3 = st.columns(3)
if col1.button(text["money_lost"], use_container_width=True, type="primary"):
    st.session_state.situation = "money_lost"
if col2.button(text["no_money"], use_container_width=True):
    st.session_state.situation = "no_money"
if col3.button(text["days_ago"], use_container_width=True):
    st.session_state.situation = "days_ago"

# 4. Show the fixed advice for the chosen situation.
situation = st.session_state.situation
if situation is not None:
    advice = ADVICE[language][situation]

    st.divider()
    st.header(advice["title"])
    for number, step in enumerate(advice["steps"], start=1):
        st.markdown(f"**{number}.** {step}")

    # On a phone, this link opens the dialer with 1930 filled in.
    if situation in ("money_lost", "days_ago"):
        st.link_button("📞 1930", "tel:1930", use_container_width=True)

    if st.button(text["start_over"]):
        st.session_state.situation = None
        st.rerun()

st.divider()
st.caption(text["disclaimer"])
