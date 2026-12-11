# Golden Hour evaluation: 40 fake cases

| Metric | Result |
|---|---|
| Extraction: amount | 40/40 (100%) |
| Extraction: date | 40/40 (100%) |
| Extraction: payment_type | 40/40 (100%) |
| Extraction: reference_number | 40/40 (100%) |
| Extraction: recipient_upi_id | 40/40 (100%) |
| Invented-fact rate (AI narratives) | 0/39 |
| Narratives flagged 'victim shared private details' | 3/40 |
| Data-leak rate (requests sent this run) | 0/120 |
| Scam-type accuracy (agent) | 34/40 (85%) |
| Correct next question (agent) | 37/40 |
| Agent: Python fallback used | 3/40 |
| Agent: actions refused by Python | 4 |
| Agent: wrong amount recorded | 1/40 |

## Scam type by category

| Expected | Correct | Agent said instead |
|---|---|---|
| digital_arrest | 4/6 | None x2 |
| investment | 5/6 | None x1 |
| job_task | 4/4 | - |
| kyc_phishing | 6/6 | - |
| malicious_app | 4/4 | - |
| sextortion | 2/3 | digital_arrest x1 |
| unclear | 2/3 | None x1 |
| upi_fraud | 7/8 | other x1 |

## Failures (write a note under each: what broke, why, what changed)

### case_008
- scam type: None (expected investment)
- next question: asked 'amount', recorded {}

### case_012
- narrative says victim shared details: "When I scanned the QR code and entered my PIN, 12,500 rupees were deducted from my account on 2026-12-03 via UPI to gajanantraders77@ybl with reference number 634902345672."

### case_017
- narrative says victim shared details: "I entered my UPI PIN."

### case_019
- scam type: None (expected unclear)
- next question: asked 'amount', recorded {}

### case_020
- scam type: other (expected upi_fraud)

### case_023
- narrative says victim shared details: "I did not give an OTP to anyone."
- agent recorded a wrong amount: 74970

### case_024
- agent action refused: REFUSED record_fact: date: the quoted words contain no date (no number, day or word like 'yesterday')

### case_026
- agent action refused: REFUSED record_fact: date: the quoted words contain no date (no number, day or word like 'yesterday')

### case_027
- agent action refused: REFUSED record_fact: amount: the amount is not in the quoted words

### case_032
- scam type: None (expected digital_arrest)
- next question: asked 'amount', recorded {}

### case_033
- scam type: None (expected digital_arrest)
- agent action refused: REFUSED set_scam_type: set_scam_type needs a quote of the victim's exact words

### case_039
- scam type: digital_arrest (expected sextortion)

