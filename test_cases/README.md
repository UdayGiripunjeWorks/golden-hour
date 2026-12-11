# Test cases

Every case here is **made up**. No real person's numbers, names or UPI IDs.

Each folder holds:
- `sms.txt`: a fake bank or UPI SMS
- `expected.json`: the correct answers, written down **before** testing

Run `python check_extraction.py` to score the extractor against them.

From Stage 4, each folder also holds:
- `story.txt`: the victim's own words (English, Hindi or Marathi), made up
- `incident.json`: how the scammer made contact, and their phone number if known

Run `python check_drafts.py` to test the complaint narratives for invented facts.
