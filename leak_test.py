"""
Leak test: prove that no victim data reaches Gemini.

It reads logs/api_requests.log, which holds a copy of EVERY text that
extract_fields() actually sent, and checks each entry:
  - with the pattern checks (cards, Aadhaar, emails), and
  - against the fake victim below, whose details appear in the test SMS.

Run it after using the app or check_extraction.py:

    python leak_test.py

The roadmap's Stage 3 goal: "No victim number appears in any API request log".
"""

import json
from pathlib import Path

from masking import VictimInfo, check_for_leaks

# The fake victim used across test_cases (every fake SMS uses account ...4821).
FAKE_VICTIM = VictimInfo(account_digits="4821")

LOG = Path("logs") / "api_requests.log"


def main():
    if not LOG.exists():
        print("No requests logged yet. Run the app or check_extraction.py first.")
        return 1

    entries = [json.loads(line) for line in LOG.read_text(encoding="utf-8").splitlines() if line.strip()]
    leaks = 0
    for number, entry in enumerate(entries, start=1):
        problems = check_for_leaks(entry["contents"], FAKE_VICTIM)
        if problems:
            leaks += 1
            print(f"LEAK in request {number} ({entry['time']}): " + "; ".join(problems))

    print(f"\nChecked {len(entries)} request(s) sent to Gemini.")
    print(f"Data-leak rate: {leaks}/{len(entries)}")
    return 1 if leaks else 0


if __name__ == "__main__":
    raise SystemExit(main())
