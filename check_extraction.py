"""
Score the extractor on the fake SMS in test_cases/.

For each case it compares Gemini's answer with expected.json, field by field,
and prints the accuracy. This is a small preview of Stage 6 (evaluation).

Run all cases:        python check_extraction.py
Run only some cases:  python check_extraction.py case_008 case_009 case_010
"""

import json
import sys
import time
from pathlib import Path

from extraction import extract_fields, normalise
from masking import mask_text

FIELDS = ["amount", "date", "payment_type", "reference_number", "recipient_upi_id"]
WAIT_SECONDS = 5         # pause between cases: Flash-Lite's free tier allows 15 calls a minute
RATE_LIMIT_WAIT = 60     # after a "too many requests" error, wait a full minute


def same(field, got, expected):
    if expected is None:
        return got in (None, "")
    if got in (None, ""):
        return False
    if field == "amount":
        return abs(float(normalise(got)) - float(expected)) < 0.01
    if field in ("payment_type", "recipient_upi_id"):
        return got.strip().lower() == str(expected).lower()
    return normalise(got).strip() == str(expected)


def run_case(sms):
    """Mask, then try up to 3 times. Return the fields, or None if Gemini kept refusing."""
    masked, _ = mask_text(sms)     # same path as the app: nothing unmasked is sent
    for attempt in range(1, 4):
        try:
            return extract_fields(masked)
        except Exception as error:
            message = str(error)
            if "429" in message or "RESOURCE_EXHAUSTED" in message:
                reason = "too many requests (free-tier limit)"
                wait = RATE_LIMIT_WAIT
            elif "503" in message or "UNAVAILABLE" in message:
                reason = "Gemini is busy"
                wait = 20
            else:
                raise
            print(f"   attempt {attempt}: {reason}. Waiting {wait} s...")
            if attempt == 3:
                print(f"   Google's message: {message[:300]}")
                return None
            time.sleep(wait)


chosen = sys.argv[1:]
cases = [c for c in sorted(Path("test_cases").glob("case_*")) if not chosen or c.name in chosen]

correct = {field: 0 for field in FIELDS}
scored, skipped = 0, []

for case in cases:
    sms = (case / "sms.txt").read_text(encoding="utf-8")
    expected = json.loads((case / "expected.json").read_text(encoding="utf-8"))
    got = run_case(sms)

    if got is None:
        print(f"{case.name}: SKIPPED (Gemini refused, try this case again later)")
        skipped.append(case.name)
        continue

    scored += 1
    wrong = []
    for field in FIELDS:
        if same(field, got.get(field), expected.get(field)):
            correct[field] += 1
        else:
            wrong.append(f"{field}: got {got.get(field)!r}, expected {expected.get(field)!r}")

    print(f"{case.name}: {'all correct' if not wrong else 'WRONG'}")
    for line in wrong:
        print("   ", line)

    if case != cases[-1]:
        time.sleep(WAIT_SECONDS)

if scored:
    print(f"\nField accuracy over {scored} case(s)")
    for field in FIELDS:
        print(f"  {field:18} {correct[field]}/{scored}  ({100 * correct[field] / scored:.0f}%)")
if skipped:
    print("\nSkipped: " + " ".join(skipped))
    print("Run them later with:  python check_extraction.py " + " ".join(skipped))
