"""
Golden Hour - Stage 2 page: paste a bank SMS, let Gemini pull out the
details, then the user checks and confirms every field.

Nothing here is used for a complaint until the user confirms it (rule 5).
"""

from pathlib import Path

import pandas as pd
import streamlit as st

from extraction import (CHECK, FIELD_LABELS, MISSING, REQUIRED_FIELDS,
                        check_fields, extract_fields)

st.set_page_config(page_title="Golden Hour: details", layout="centered")
st.title("Transaction details")
st.warning("Prototype: paste **fake** SMS only. Hiding personal numbers comes in Stage 3.")

# ---- 1. Get the SMS text ------------------------------------------------
samples = sorted(Path("test_cases").glob("case_*/sms.txt"))
choice = st.selectbox(
    "Load a fake test SMS (or paste your own below)",
    ["-"] + [path.parent.name for path in samples],
)
default_text = ""
if choice != "-":
    default_text = (Path("test_cases") / choice / "sms.txt").read_text(encoding="utf-8")

sms_text = st.text_area("Bank SMS", value=default_text, height=130)

if st.button("Extract details", type="primary", disabled=not sms_text.strip()):
    with st.spinner("Reading the SMS..."):
        try:
            st.session_state.fields = extract_fields(sms_text)
            st.session_state.sms_text = sms_text
            st.session_state.pop("confirmed_facts", None)
        except Exception as error:
            if "503" in str(error) or "UNAVAILABLE" in str(error):
                st.error("Gemini is busy right now. Try again in a minute.")
            else:
                st.error(f"Could not read the SMS: {error}")

# ---- 2. Confirmation table ---------------------------------------------
if "fields" in st.session_state:
    fields = st.session_state.fields
    results = check_fields(fields, st.session_state.sms_text)

    st.subheader("Check every row")
    st.caption("First fix any wrong value by double-clicking it. Then tick **Correct** for each row.")

    table = pd.DataFrame({
        "Field": [FIELD_LABELS[f] for f in FIELD_LABELS],
        "Value": [fields.get(f) or "" for f in FIELD_LABELS],
        "Check": [results[f][0] for f in FIELD_LABELS],
        "Note": [results[f][1] for f in FIELD_LABELS],
        "Correct": [False] * len(FIELD_LABELS),
    })
    edited = st.data_editor(
        table,
        hide_index=True,
        use_container_width=True,
        disabled=["Field", "Check", "Note"],
        key=f"editor_{hash(st.session_state.sms_text)}",
    )

    # Read back what the user typed, and re-check the edited values.
    new_fields = {f: (v.strip() or None) for f, v in zip(FIELD_LABELS, edited["Value"])}
    if new_fields != fields:
        st.session_state.fields = new_fields
        st.rerun()

    ticked = dict(zip(FIELD_LABELS, edited["Correct"]))
    missing = [FIELD_LABELS[f] for f in REQUIRED_FIELDS if not new_fields.get(f)]
    unticked = [FIELD_LABELS[f] for f in REQUIRED_FIELDS if not ticked[f]]
    warnings = [FIELD_LABELS[f] for f in FIELD_LABELS
                if results[f][0] in (CHECK, MISSING) and new_fields.get(f)]

    if missing:
        st.info("Still needed: " + ", ".join(missing))
    elif unticked:
        st.info("Please tick **Correct** for: " + ", ".join(unticked))
    if warnings:
        st.warning("Look again at: " + ", ".join(warnings))

    if st.button("Save confirmed details", disabled=bool(missing or unticked)):
        st.session_state.confirmed_facts = {
            f: {"value": new_fields[f], "source": "sms", "confirmed_by_user": bool(ticked[f])}
            for f in FIELD_LABELS if new_fields.get(f)
        }

if "confirmed_facts" in st.session_state:
    st.success("Saved. These confirmed facts will fill the complaint drafts in Stage 4.")
    st.json(st.session_state.confirmed_facts)
