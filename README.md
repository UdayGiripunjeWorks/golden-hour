# Golden Hour

**A Marathi, Hindi and English assistant that helps cyber-fraud victims act in the first hour after a scam.**

It shows the right emergency step at once, reads the bank SMS or payment screenshot, asks for what is
missing one question at a time, and prepares the cybercrime complaint, a bank dispute letter and an
evidence folder, from facts the victim has confirmed.

It never promises money back, never files anything by itself, and never invents facts.
Built and tested with **fake data only**.

> Demo video: *(link to be added)*

## Why

Recovery of money lost to cyber fraud depends on reporting fast, while the money is still in the
first accounts. In Nagpur alone there were over 18,000 cybercrime complaints and more than ₹131 crore
lost between January and late 2026 ([The420.in](https://the420.in/nagpur-cybercrime-fraud-financial-losses/)),
and about 60% of the city's victims in 2025 were senior citizens
([Nagpur Today](https://www.nagpurtoday.in/rs-45-77-crore-lost-to-cyber-fraud-in-2025-60-victims-senior-citizens-in-nagpur/)).
Victims, especially elderly and non-English speakers, lose the golden hour panicking or struggling
with an English portal that asks for exact details like the UTR number.

## How it works

```mermaid
flowchart LR
    A[Victim] --> B["1. Emergency screen<br/>fixed advice, no AI, works offline"]
    A --> C["2. SMS or screenshot<br/>OCR on the laptop"]
    C --> D["3. Masking<br/>victim's details hidden,<br/>scammer's kept"]
    D --> E["4. Gemini<br/>extracts fields as JSON"]
    E --> F["5. Python checks<br/>+ victim confirms each field"]
    A --> G["6. Intake agent<br/>scam type, one question at a time"]
    G --> F
    F --> H["7. Drafts from fixed templates<br/>complaint, bank letter, checklist"]
    F --> I["8. Evidence folder<br/>files + SHA-256 fingerprints"]
```

AI is used for only three fuzzy jobs: reading messy SMS text, writing a short "what happened"
paragraph from the victim's own words, and the intake conversation. Everything that must be
right (safety advice, privacy, checks, documents, the final decision) is plain Python or the victim.

## Results (40 fake cases, `python evaluate.py`)

Run 1 was before the Stage 6 fixes, run 2 after. Both runs are kept (`results_run1/`, `results/`).

| Metric | Run 1 | Run 2 |
|---|---|---|
| Extraction: amount, date, payment type, UTR, scammer's UPI ID | 40/40 each | **40/40 each** |
| Data-leak rate: victim data in requests sent to the AI | 0/122 | **0/120** |
| Invented facts in AI-written complaint descriptions (automatic check) | 2/39 (false alarms) | **0/39** |
| Scam-type accuracy (intake agent) | 36/40 | 34/40 (34/37 when the AI answered) |
| Correct next question (intake agent) | 40/40 | 37/40 (37/37 when the AI answered) |
| Agent actions refused by Python | 17 | **4** |
| Prompt injection hidden inside an SMS | ignored | ignored |

In run 2 the AI did not answer at all for 3 agent turns (a short rate limit). Python then asked a
safe fixed question in the victim's language, exactly as designed, but those turns count as misses.
Retries for the per-minute limit were added afterwards. Results also vary a little between runs
even at temperature 0 (for example case_020 was `upi_fraud` in run 1 and `other` in run 2), so a
single run's score is an estimate, not an exact number.

The 30 newer cases are built from real scam patterns reported in Vidarbha and Maharashtra:
fake army sellers on OLX, QR codes "to receive money" from crop buyers, Ladki Bahin e-KYC fees,
fake MSEDCL power-cut messages, wedding-card / RTO-challan / PM Kisan APKs, digital arrest,
IPO and crypto groups, task jobs and sextortion. Every failure is written up in
[docs/BUILD_LOG.md](docs/BUILD_LOG.md), with what broke, why, and what changed.

## Safety design: the AI suggests, Python enforces

Prompt rules alone failed in testing (the AI still wrote that a victim "shared the OTP" after being
told not to). So every rule that matters is enforced in code:

| Risk | What the code does |
|---|---|
| Victim data reaching the AI | Screenshots are read locally with Tesseract; account, card, Aadhaar (Verhoeff checksum), phone, UPI ID and name are masked; a leak check refuses to send, and every request is logged and audited (`leak_test.py`) |
| AI inventing a fact | Every number, UPI ID and link in AI text must appear in the source; extracted values must appear in the SMS; agent facts need the victim's exact words as a quote |
| Agent doing something unsafe | Only 5 allowed tools; arguments checked; questions mentioning OTP, PIN, password, CVV, account or Aadhaar are replaced; at most 3 AI calls per answer and 8 questions |
| Admissions that hurt a bank dispute | Any sentence saying the victim shared private details is shown to them to confirm or delete |
| Bad input | Blurry screenshots are blocked; links are checked without being opened |
| Wrong documents | Fixed templates filled with confirmed facts only; unknown fields say "not provided" |
| AI down or quota used up | Emergency advice and fixed questions need no AI |

## Run it (Windows)

Needs Python 3.12+ and [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki) with the Hindi
and Marathi language packs.

```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
copy .env.example .env      # then paste your Gemini API key into .env
python -m streamlit run app.py
```

## Tests

Offline (no AI, no internet):

```
python test_masking.py      # 13 tests
python test_drafts.py       # 18 tests
python test_agent.py        # 20 tests, with a fake AI that misbehaves on purpose
python test_links.py        # 15 tests
python test_evidence.py     # 10 tests
```

With the AI: `python evaluate.py` runs everything on all 40 cases and writes `results/RESULTS.md`.

## Project structure

| File | Job |
|---|---|
| `app.py`, `emergency_advice.py` | Emergency screen (no AI) |
| `pages/` | Extract details, Tell us what happened, Complaint drafts, Evidence folder |
| `ocr.py` | Screenshot to text on the laptop, with a quality check |
| `masking.py` | Hide the victim's details, keep the scammer's; leak check |
| `gemini_client.py` | The only code that calls the AI: leak check, local log, retries |
| `extraction.py` | SMS to fields (AI) plus format and grounding checks (Python) |
| `agent.py` | Intake agent: tool allowlist, argument checks, step limits |
| `drafts.py`, `amounts.py` | Complaint templates, narrative check, amounts in words ("35 हजार") |
| `links.py`, `evidence.py` | Passive link checks; evidence folder with SHA-256 fingerprints |
| `test_cases/` | 40 fake cases with answer keys written before testing |

## Known limits

- One transaction per case; real frauds often have several debits.
- One scam type per case; some cases are two (sextortion followed by a fake police call).
- Names without a label are hidden only if the victim types their own name.
- Tested only on fake cases written by the developer; not yet tried by real users.

## What a real launch would need

Login and access control, a fixed data-retention period, blurring sensitive parts of images, checking
the AI providers' data terms before any real victim data, domain-reputation lookups for links, and
testing with real people (3 to 5 users on fake scenarios is the next step).
