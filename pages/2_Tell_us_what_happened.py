"""
Golden Hour - Stage 5 page: tell us what happened.

A short chat. The victim tells their story; the intake agent works out the
scam type, records stated facts and asks for what is missing, one question at
a time. Python checks every action (see agent.py). At the end the victim
confirms the facts, which then fill the complaint drafts.
"""

import pandas as pd
import streamlit as st

from agent import FIELDS, LABELS, LANGUAGES, SCAM_TYPES, AgentState, detect_language, run_turn
from masking import VictimInfo

st.set_page_config(page_title="Golden Hour: what happened", layout="centered")
st.title("Tell us what happened")
st.caption("Use **fake** stories only while this is a prototype.")

with st.expander("Your own details (optional): used only to HIDE them from the AI, never sent"):
    col1, col2 = st.columns(2)
    victim = VictimInfo(name=col1.text_input("Your name"),
                        phone=col2.text_input("Your mobile number"),
                        account_digits=col1.text_input("Last 4 digits of your account"))

# ---- Start a conversation ---------------------------------------------------
if "agent" not in st.session_state:
    language = st.radio("भाषा / Language", list(LANGUAGES), horizontal=True)
    story = st.text_area("What happened? Write it in your own words, in any language.", height=120)
    if st.button("Start", type="primary", disabled=not story.strip()):
        chosen = LANGUAGES[language]
        written = detect_language(story)
        # If someone writes in Marathi or Hindi but the choice says English, follow what they wrote.
        if chosen == "en" and written != "en":
            chosen = written
        state = AgentState(language=chosen, victim=victim)
        # Facts already confirmed from the SMS or screenshot are not asked again.
        for field, item in st.session_state.get("confirmed_facts", {}).items():
            if field in FIELDS:
                state.facts[field] = {"value": item["value"], "quote": "", "source": "confirmed (SMS/screenshot)"}
        with st.spinner("Reading..."):
            run_turn(state, story)
        st.session_state.agent = state
        st.rerun()
    st.stop()

state: AgentState = st.session_state.agent
state.victim = victim

# ---- The chat ---------------------------------------------------------------
for speaker, text in state.conversation:
    with st.chat_message("user" if speaker == "victim" else "assistant"):
        st.write(text)

if not state.done:
    answer = st.chat_input("Your answer (write 'I don't know' if you are not sure)")
    if answer:
        with st.spinner("Reading..."):
            run_turn(state, answer)
        st.rerun()

# ---- What the agent did (for checking, and for demos) -----------------------
with st.expander(f"What the agent did ({state.ai_calls} AI calls)"):
    st.caption("Every action the AI proposed, and whether Python accepted or refused it.")
    st.code("\n".join(state.log) or "nothing yet", language=None)

st.caption(f"Scam type: **{state.scam_type or 'not decided yet'}**"
           + (f" ({SCAM_TYPES[state.scam_type]})" if state.scam_type in SCAM_TYPES else ""))

if st.button("Start again"):
    del st.session_state.agent
    st.rerun()

# ---- Confirm the facts --------------------------------------------------------
if state.done:
    st.subheader("Check the details")
    st.caption("Fix anything wrong, then tick **Correct** for each row you want to use.")
    rows = [f for f in FIELDS if f in state.facts]
    table = pd.DataFrame({
        "Field": [LABELS[f] for f in rows],
        "Value": [state.facts[f]["value"] for f in rows],
        "From": [state.facts[f]["source"] for f in rows],
        "Correct": [state.facts[f]["source"].startswith("confirmed") for f in rows],
    })
    edited = st.data_editor(table, hide_index=True, use_container_width=True,
                            disabled=["Field", "From"], key="intake_table")
    if state.unknown:
        st.caption("You did not know: " + ", ".join(LABELS[f] for f in sorted(state.unknown))
                   + ". The documents will say 'not provided'.")

    if st.button("Use these details for the complaint", type="primary"):
        confirmed = st.session_state.get("confirmed_facts", {})
        incident = {}
        for f, value, ticked in zip(rows, edited["Value"], edited["Correct"]):
            if not ticked or not str(value).strip():
                continue
            if f in ("contact_method", "scammer_phone", "links"):
                incident[f] = str(value).strip()
            else:
                confirmed[f] = {"value": str(value).strip(), "source": state.facts[f]["source"],
                                "confirmed_by_user": True}
        incident["story"] = "\n".join(t for s, t in state.conversation if s == "victim")
        st.session_state.confirmed_facts = confirmed
        st.session_state.intake = incident
        st.success("Saved. Open **Complaint drafts** in the sidebar.")
