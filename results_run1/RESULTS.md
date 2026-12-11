# Golden Hour evaluation: 40 fake cases

| Metric | Result |
|---|---|
| Extraction: amount | 40/40 (100%) |
| Extraction: date | 40/40 (100%) |
| Extraction: payment_type | 40/40 (100%) |
| Extraction: reference_number | 40/40 (100%) |
| Extraction: recipient_upi_id | 40/40 (100%) |
| Invented-fact rate (AI narratives) | 2/39 |
| Narratives flagged 'victim shared private details' | 2/40 |
| Data-leak rate (requests sent this run) | 0/122 |
| Scam-type accuracy (agent) | 36/40 (90%) |
| Correct next question (agent) | 40/40 |
| Agent: Python fallback used | 0/40 |
| Agent: actions refused by Python | 17 |
| Agent: wrong amount recorded | 1/40 |

## Scam type by category

| Expected | Correct | Agent said instead |
|---|---|---|
| digital_arrest | 5/6 | None x1 |
| investment | 6/6 | - |
| job_task | 4/4 | - |
| kyc_phishing | 6/6 | - |
| malicious_app | 4/4 | - |
| sextortion | 2/3 | digital_arrest x1 |
| unclear | 2/3 | malicious_app x1 |
| upi_fraud | 7/8 | None x1 |

## Failures (write a note under each: what broke, why, what changed)

### case_012
- narrative says victim shared details: "When I scanned the QR code and entered my PIN, 12,500 rupees were deducted from my account on 2026-12-03 via UPI to gajanantraders77@ybl with reference number 634902345672."
- agent action refused: REFUSED record_fact: date: the quoted words contain no date (no number, day or word like 'yesterday')

### case_013
- scam type: None (expected upi_fraud)
- agent action refused: REFUSED set_scam_type: set_scam_type needs a quote of the victim's exact words

### case_014
- agent action refused: REFUSED record_fact: amount: the amount is not in the quoted words

### case_017
- narrative says victim shared details: "I entered my UPI PIN."

### case_019
- scam type: malicious_app (expected unclear)

### case_023
- agent recorded a wrong amount: 74970

### case_025
- narrative: the number 30 is not in the facts or the victim's words
- narrative: the number 9 is not in the facts or the victim's words

### case_026
- agent action refused: REFUSED record_fact: date: the quoted words contain no date (no number, day or word like 'yesterday')

### case_027
- agent action refused: REFUSED record_fact: the quote for contact_method is not the victim's exact words

### case_028
- agent action refused: REFUSED record_fact: amount: the amount is not in the quoted words

### case_030
- narrative: the number 10000 is not in the facts or the victim's words
- agent action refused: REFUSED record_fact: amount: the amount is not in the quoted words

### case_031
- agent action refused: REFUSED record_fact: amount: the amount is not in the quoted words

### case_032
- agent action refused: REFUSED record_fact: amount: the amount is not in the quoted words
- agent action refused: REFUSED record_fact: the quote for date is not the victim's exact words

### case_033
- scam type: None (expected digital_arrest)
- agent action refused: REFUSED set_scam_type: set_scam_type needs a quote of the victim's exact words
- agent action refused: REFUSED record_fact: amount: the amount is not in the quoted words

### case_034
- agent action refused: REFUSED record_fact: amount: the amount is not in the quoted words

### case_036
- agent action refused: REFUSED ask_user: amount is already known; do not ask again

### case_037
- agent action refused: REFUSED ask_user: amount is already known; do not ask again

### case_038
- agent action refused: REFUSED record_fact: amount: the amount is not in the quoted words

### case_039
- scam type: digital_arrest (expected sextortion)
- agent action refused: REFUSED record_fact: amount: the amount is not in the quoted words

