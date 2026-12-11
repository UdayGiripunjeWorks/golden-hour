"""
Golden Hour - Stage 7 page: check links and build the evidence folder.

Links are checked WITHOUT opening them. All files stay on this laptop in
cases/<case id>/, with a SHA-256 fingerprint of each one in the report.
"""

import pandas as pd
import streamlit as st

from evidence import CASES_DIR, build_case, new_case_id, verify_case, zip_case
from links import check_link, find_links

st.set_page_config(page_title="Golden Hour: evidence", layout="centered")
st.title("Evidence folder")
st.caption("Everything here stays on this laptop. Nothing is uploaded. Use **fake** data while testing.")

facts = {f: item["value"] for f, item in st.session_state.get("confirmed_facts", {}).items()}
intake = st.session_state.get("intake", {})

# ---- 1. Link check -----------------------------------------------------------
st.subheader("1. Check a suspicious link")
st.caption("Paste the message or link they sent. The link is NOT opened; only its text is checked.")
link_text = st.text_area("Message or link", value=intake.get("links", ""), height=80)
links = find_links(link_text)
for link in links:
    check = check_link(link)
    if check.signs:
        st.error(f"**{link}**: {check.verdict}\n\n" + "\n".join(f"- {s}" for s in check.signs))
    else:
        st.info(f"**{link}**: no warning signs found. This does NOT mean it is safe; do not open it "
                "if you are not sure.")
if link_text.strip() and not links:
    st.caption("No link or app file found in this text.")

# ---- 2. Evidence ---------------------------------------------------------------
st.subheader("2. Add your evidence")
screens = st.file_uploader("Payment screenshots, chat screenshots (PNG or JPG)",
                           type=["png", "jpg", "jpeg"], accept_multiple_files=True)
st.caption("Bank SMS or WhatsApp messages: paste each one, with when you received it.")
messages_table = st.data_editor(
    pd.DataFrame({"Received (date and time)": [""], "Message": [""]}),
    num_rows="dynamic", hide_index=True, use_container_width=True, key="messages")

st.caption("Timeline: what happened, in order.")
timeline_table = st.data_editor(
    pd.DataFrame({"When": ["", ""], "What happened": ["", ""]}),
    num_rows="dynamic", hide_index=True, use_container_width=True, key="timeline")

if facts:
    with st.expander("Confirmed transaction details (from the earlier pages)"):
        st.json(facts)
else:
    st.info("No confirmed transaction details yet. Confirm them on **Extract details** or "
            "**Tell us what happened** first, or the report will say 'none'.")

# ---- 3. Build ------------------------------------------------------------------
st.subheader("3. Make the evidence folder")
if st.button("Make the evidence folder", type="primary"):
    messages = [(str(w).strip(), str(m).strip()) for w, m in
                zip(messages_table["Received (date and time)"], messages_table["Message"]) if str(m).strip()]
    timeline = [(str(w).strip(), str(t).strip()) for w, t in
                zip(timeline_table["When"], timeline_table["What happened"]) if str(t).strip()]
    folder = build_case(
        new_case_id(), facts,
        screenshots=[(f.name, f.getvalue()) for f in (screens or [])],
        messages=messages, links=links, timeline=timeline,
    )
    st.session_state.evidence_folder = str(folder)

if "evidence_folder" in st.session_state:
    from pathlib import Path
    folder = Path(st.session_state.evidence_folder)
    st.success(f"Saved on this laptop in **{folder.resolve()}**")
    st.code((folder / "evidence_report.txt").read_text(encoding="utf-8"), language=None)
    st.download_button("Download the folder as a .zip (for a pen drive or email to police)",
                       zip_case(folder), file_name=f"{folder.name}.zip", mime="application/zip")
    if st.button("Check that no file has changed"):
        problems = verify_case(folder)
        if problems:
            st.error("Changed or missing: " + "; ".join(problems))
        else:
            st.success("Every file matches its fingerprint.")
