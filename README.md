# Golden Hour

A Marathi, Hindi and English assistant that helps cyber-fraud victims act in the first hour after a scam:
it shows the right emergency step at once, reads payment SMS and screenshots, and drafts the
cybercrime complaint and bank letter from facts the victim has confirmed.

It never promises money back, never files anything by itself, and never invents facts.

> Status: Stage 4 (complaint drafts). Built with fake data only.

## Setup (Windows)

```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env`, paste your Gemini API key, then:

```
python hello_gemini.py
```

## Run the app

```
python -m streamlit run app.py
```

## Score the extractor on the fake test SMS

```
python check_extraction.py
```

## Results so far

**Stage 2, SMS extraction** (10 fake SMS, `gemini-3.5-flash-lite`, 11 Dec 2026)

| Field | Correct |
|---|---|
| Amount | 10/10 |
| Date | 10/10 |
| Payment type | 10/10 |
| Reference number | 10/10 |
| Scammer's UPI ID | 10/10 |

Limits of this result: the 10 cases were written by the developer, so they are cleaner than real
messages. Stage 6 extends the test set to 40 cases with messier and incomplete SMS.

**Model choice:** the free tier allows 20 requests a day for Gemini Flash but 500 for Flash-Lite.
Flash-Lite matched Flash on these cases (Flash scored 7/7 before hitting its daily limit), so
Flash-Lite is the default.

**Stage 3, privacy: masking + leak test** (11 Dec 2026)

| Check | Result |
|---|---|
| Masking unit tests (`python test_masking.py`) | 11/11 pass |
| Data-leak rate: requests to Gemini containing victim data (`python leak_test.py`) | **0/13** |
| Extraction accuracy after masking (10 fake SMS) | 10/10 on every field |
| Local OCR on a clear fake screenshot | 28 words, 95% confidence |

How privacy works:
- Screenshots are read on the laptop with Tesseract (English, Hindi, Marathi). Images are never sent.
- The victim's account, card, Aadhaar (Verhoeff checksum), phone, UPI ID, name and email are replaced
  with labels like `[ACCOUNT_1]`. The scammer's UPI ID, account and the transaction reference are kept,
  because the complaint needs them.
- The app shows the exact masked text ("What the AI will see") before anything is sent.
- `extract_fields()` is the only function that calls Gemini; it refuses to send if a leak check fails,
  and logs every request locally so `leak_test.py` can audit it.
- Known limit: a name without a label (e.g. "From: Ramesh Patil") is only hidden if the user types it in.

**Stage 4, complaint drafts** (11 Dec 2026)

Documents (cybercrime.gov.in sheet, bank letter, evidence checklist) are fixed templates filled
by Python with confirmed facts only; unknown fields say "not provided". AI writes only the short
incident description, from the victim's own words (masked first, unmasked on the laptop).

| Check | Result |
|---|---|
| Invented-fact rate, automatic check of numbers, UPI IDs and links (10 fake stories, `python check_drafts.py`) | **0/10** |
| Meaning errors found by reading the 10 paragraphs | 1 serious, 2 minor (below) |
| Data-leak rate, all requests so far (`python leak_test.py`) | **0/39** |
| Offline tests (`python test_drafts.py`) | 13/13 pass |

The automatic check cannot catch a wrong meaning, so the victim must approve the description.
Reading the output by hand found:
- case_009 (serious): the AI added "which I provided" about the card details and OTP. The victim
  never said that, and it could weaken their dispute with the bank. A prompt rule forbidding this
  did NOT stop it (next run: "I followed their instructions and shared the information"). So Python
  now flags every sentence saying the victim shared private details (OTP, PIN, card details...),
  and the documents stay hidden until the victim deletes it or confirms it is true.
  On the 10 real AI paragraphs this flag caught case_009 and nothing else.
- case_001 (minor): the payment date was also used as the date of the call. Fixed by a prompt rule.
- case_003 (minor): "OLX" became "a website and app". Fixed by a prompt rule.
- Manual test: Marathi "फोन बंद झाला" (phone switched off) became "the call was disconnected".

**Failures found and fixed**

- Marathi SMS: the reference came back in Devanagari digits (६३४८…). Python now converts it to 0-9.
- Masking: the victim's name matched inside their UPI ID ("[NAME]g@oksbi"). UPI IDs are now masked first
  and names match whole words only.
- Masking: a scammer's 10-digit phone number was hidden as an "account number". Mobile numbers are now skipped there.
- Masking: "Reference No:" after "Mode: IMPS" was not recognised as a reference, so the UTR was hidden.
  A reference must now contain a digit, so the label search no longer swallows the next word.
