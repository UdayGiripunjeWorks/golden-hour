"""
Golden Hour - transaction details page (Stages 2 and 3).

  SMS text or screenshot
      -> (screenshot) local OCR with Tesseract, user can fix the text
      -> masking: victim's details hidden, scammer's kept
      -> leak check: refuse to send if anything sensitive is left
      -> Gemini reads the MASKED text only
      -> confirmation table: the user approves every key field

Nothing is used for a complaint until the user confirms it (rule 5).
"""

from pathlib import Path

import pandas as pd
import streamlit as st
from PIL import Image

from extraction import (CHECK, FIELD_LABELS, MISSING, REQUIRED_FIELDS,
                        LeakError, check_fields, extract_fields)
from masking import VictimInfo, check_for_leaks, mask_text

st.set_page_config(page_title="Golden Hour: details", layout="centered")
st.title("Transaction details")
st.warning("Prototype: use **fake** SMS and screenshots only.")

# ---- 0. The victim's own details: used only to hide them -------------------
with st.expander("Your own details (optional): used only to HIDE them, never sent"):
    st.caption("Fill these in so your name, number and account never reach the AI.")
    col1, col2 = st.columns(2)
    victim = VictimInfo(
        name=col1.text_input("Your name"),
        phone=col2.text_input("Your mobile number"),
        upi_id=col1.text_input("Your UPI ID"),
        account_digits=col2.text_input("Last 4 digits of your account"),
    )

# ---- 1. Get the text: paste an SMS, or upload a screenshot -----------------
sms_tab, screenshot_tab = st.tabs(["Paste SMS", "Upload screenshot"])

with sms_tab:
    samples = sorted(Path("test_cases").glob("case_*/sms.txt"))
    choice = st.selectbox("Load a fake test SMS (or paste your own below)",
                          ["-"] + [path.parent.name for path in samples])
    default_text = ""
    if choice != "-":
        default_text = (Path("test_cases") / choice / "sms.txt").read_text(encoding="utf-8")
    sms_text = st.text_area("Bank SMS", value=default_text, height=130)

with screenshot_tab:
    upload = st.file_uploader("Payment screenshot (PNG or JPG). It is read on this laptop only.",
                              type=["png", "jpg", "jpeg"])
    ocr_text = ""
    ocr_unclear_and_unedited = False
    if upload is not None:
        image = Image.open(upload)
        st.image(image, width=280)
        try:
            from ocr import read_image   # imported here so the SMS tab works even without Tesseract
            with st.spinner("Reading the screenshot on this laptop..."):
                result = read_image(image)
        except Exception as error:
            st.error(f"Could not run Tesseract: {error}")
            result = None
        if result is not None:
            if result.is_clear:
                st.success(f"Read {result.word_count} words (confidence {result.confidence:.0f}%).")
            else:
                st.error(result.reason + f" (confidence {result.confidence:.0f}%)")
            ocr_text = st.text_area("Text found in the screenshot. Fix any mistakes before continuing.",
                                    value=result.text, height=200, key=f"ocr_{upload.name}")
            # A blurry picture gives garbled text. Never let the AI guess from it:
            # block Extract until the user uploads a clearer image or fixes the text by hand.
            ocr_unclear_and_unedited = (not result.is_clear) and ocr_text.strip() == result.text.strip()

source_text = ocr_text if ocr_text.strip() else sms_text
if upload is not None and ocr_text.strip() and sms_text.strip():
    st.info("Using the **screenshot** text. Remove the screenshot to use the pasted SMS instead.")

# ---- 2. Mask, and show exactly what would be sent --------------------------
if source_text.strip():
    masked, found = mask_text(source_text, victim)
    leaks = check_for_leaks(masked, victim)

    st.subheader("What the AI will see")
    st.caption("Only this text leaves the laptop. Your details are replaced by [labels].")
    st.code(masked, language=None, wrap_lines=True)
    if found:
        kinds = sorted({kind for kind, _ in found})
        st.caption("Hidden: " + ", ".join(f"{kind.lower().replace('_', ' ')}" for kind in kinds))
    if leaks:
        st.error("Not safe to send: " + "; ".join(leaks) + ". Fix the text above first.")
    if ocr_unclear_and_unedited:
        st.error("The screenshot text is unclear, so it will not be sent. "
                 "Upload a clearer screenshot, or correct the text above by hand.")

    if st.button("Extract details", type="primary", disabled=bool(leaks) or ocr_unclear_and_unedited):
        with st.spinner("Reading the details..."):
            try:
                st.session_state.fields = extract_fields(masked, victim)
                st.session_state.sms_text = masked
                st.session_state.pop("confirmed_facts", None)
            except LeakError as error:
                st.error(str(error))
            except Exception as error:
                if "503" in str(error) or "UNAVAILABLE" in str(error):
                    st.error("Gemini is busy right now. Try again in a minute.")
                elif "429" in str(error):
                    st.error("Today's free AI limit is used up. Try again later.")
                else:
                    st.error(f"Could not read the text: {error}")

# ---- 3. Confirmation table --------------------------------------------------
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
            f: {"value": new_fields[f], "source": "sms or screenshot", "confirmed_by_user": bool(ticked[f])}
            for f in FIELD_LABELS if new_fields.get(f)
        }

if "confirmed_facts" in st.session_state:
    st.success("Saved. These confirmed facts will fill the complaint drafts in Stage 4.")
    st.json(st.session_state.confirmed_facts)
