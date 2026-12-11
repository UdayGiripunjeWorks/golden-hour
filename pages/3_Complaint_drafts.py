"""
Golden Hour - Stage 4 page: complaint drafts.

Confirmed facts (from the details page) + the victim's own words
  -> AI writes ONE short "what happened" paragraph (masked story only)
  -> Python checks that paragraph for invented facts
  -> fixed templates: cybercrime.gov.in sheet, bank letter, evidence checklist

The app never files anything. The victim copies, checks and submits (rule 10).
"""

import json
from pathlib import Path

import streamlit as st

from drafts import (EVIDENCE_ITEMS, bank_letter, complaint_sheet, evidence_known,
                    facts_as_text, find_invented_facts, find_sensitive_claims, write_narrative)
from masking import VictimInfo

st.set_page_config(page_title="Golden Hour: complaint drafts", layout="centered")
st.title("Complaint drafts")
st.caption("Golden Hour prepares drafts only. You check them and submit them yourself.")

# ---- 0. Confirmed facts from the details page ------------------------------
if "confirmed_facts" not in st.session_state:
    st.info("First confirm the details on the **Extract details** or **Tell us what happened** page.")
    if st.button("For testing: load fake case_001"):
        expected = json.loads(Path("test_cases/case_001/expected.json").read_text(encoding="utf-8"))
        st.session_state.confirmed_facts = {
            k: {"value": str(expected[k]), "source": "test case", "confirmed_by_user": True}
            for k in ["amount", "date", "payment_type", "reference_number"] if expected.get(k)
        }
        st.session_state.confirmed_facts["bank_or_app"] = {"value": "SBI", "source": "test case",
                                                           "confirmed_by_user": True}
        st.rerun()
    st.stop()

facts = {field: item["value"] for field, item in st.session_state.confirmed_facts.items()}
with st.expander("Confirmed transaction details", expanded=False):
    st.json(facts)

# ---- 1. About the victim: fills the documents, and tells masking what to hide
st.subheader("About you")
st.caption("Stays on this laptop. Used to fill the documents and to hide these details from the AI.")
col1, col2 = st.columns(2)
person = {
    "name": col1.text_input("Your full name"),
    "mobile": col2.text_input("Your mobile number"),
    "account_last4": col1.text_input("Last 4 digits of your account"),
    "ncrp_ack": col2.text_input("cybercrime.gov.in acknowledgement no. (if you have it)"),
    "address": st.text_input("Your address (optional)"),
}
victim = VictimInfo(name=person["name"], phone=person["mobile"], account_digits=person["account_last4"])

# ---- 2. What happened, in the victim's own words ---------------------------
st.subheader("What happened")
col1, col2 = st.columns(2)
intake = st.session_state.get("intake", {})   # filled by the "Tell us what happened" page
methods = ["", "Phone call", "Video call", "WhatsApp", "SMS", "Telegram", "Social media", "Website / app", "Other"]
if intake.get("contact_method") and intake["contact_method"] not in methods:
    methods.append(intake["contact_method"])
incident = {
    "contact_method": col1.selectbox("How did they contact you?", methods,
                                     index=methods.index(intake.get("contact_method", ""))),
    "scammer_phone": col2.text_input("Their phone number (if any)", value=intake.get("scammer_phone", "")),
    "links": st.text_input("Links or websites they sent (if any)", value=intake.get("links", "")),
    "story": st.text_area("In your own words: what happened? (Marathi, Hindi or English)",
                          value=intake.get("story", ""), height=120),
}

if st.button("Make the drafts", type="primary"):
    with st.spinner("Writing the description..."):
        narrative, source = write_narrative(facts, incident, victim)
    st.session_state.narrative = narrative
    st.session_state.narrative_source = source

if "narrative" not in st.session_state:
    st.stop()

# ---- 3. The AI paragraph, checked for invented facts ------------------------
st.subheader("Incident description")
if st.session_state.narrative_source == "template":
    st.info("The AI was not available, so a simple description made only from your confirmed facts is used.")
narrative = st.text_area("Check it, and edit anything that is not exactly right.",
                         value=st.session_state.narrative, height=150)

source_text = facts_as_text(facts, incident) + "\n" + incident["story"] + "\n" + incident["links"]
problems = find_invented_facts(narrative, source_text)
if problems:
    st.error("Possible invented facts, please check: " + "; ".join(problems))
else:
    st.success("Every number, UPI ID and link in this description matches your facts or your own words.")

claims = find_sensitive_claims(narrative)
if claims:
    st.warning("**Please check carefully.** This description says you shared private details:\n\n"
               + "\n".join(f"- *{c}*" for c in claims)
               + "\n\nKeep this only if it is true. If you did NOT share them, delete it above. "
                 "Banks look closely at this in a dispute.")
    if not st.checkbox("I have checked this sentence and it is true"):
        st.info("Tick the box above, or delete the sentence, to see the documents.")
        st.stop()

# ---- 4. The documents --------------------------------------------------------
complaint_tab, bank_tab, evidence_tab = st.tabs(["cybercrime.gov.in", "Bank letter", "Evidence checklist"])

with complaint_tab:
    sheet = complaint_sheet(facts, person, incident, narrative)
    st.code(sheet, language=None, wrap_lines=True)
    st.download_button("Download as text file", sheet, file_name="cybercrime_complaint_draft.txt")

with bank_tab:
    letter = bank_letter(facts, person, narrative)
    st.code(letter, language=None, wrap_lines=True)
    st.download_button("Download as text file", letter, file_name="bank_letter_draft.txt")

with evidence_tab:
    st.caption("Tick what you already have. Keep the originals; do not delete anything.")
    known = evidence_known(facts, person, incident)
    missing = []
    for key, label in EVIDENCE_ITEMS:
        if not st.checkbox(label, value=known.get(key, False), key=f"evidence_{key}"):
            missing.append(label)
    if missing:
        st.warning("Still to collect: " + "; ".join(missing))
    else:
        st.success("You have everything on the list.")
