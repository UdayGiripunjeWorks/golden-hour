"""
Stage 4 test: does the AI invent facts in the incident description?

For each fake case: confirmed facts (from expected.json) + the victim's own
words (story.txt) -> AI writes the narrative -> Python checks every number,
UPI ID and link in it against the inputs.

Goal from the roadmap: no invented fact across 10 test cases.
Read the printed narratives yourself too: the checker cannot catch everything
(for example an invented emotion or a wrong order of events).

    python check_drafts.py
"""

import json
import time
from pathlib import Path

from drafts import facts_as_text, find_invented_facts, find_sensitive_claims, write_narrative
from masking import VictimInfo

FAKE_VICTIM = VictimInfo(name="Ramesh Patil", phone="9876543210", account_digits="4821")
FACT_KEYS = ["amount", "date", "payment_type", "reference_number", "recipient_upi_id"]

cases = sorted(Path("test_cases").glob("case_*"))
invented_cases, template_cases, claim_cases = [], [], []

for case in cases:
    expected = json.loads((case / "expected.json").read_text(encoding="utf-8"))
    incident = json.loads((case / "incident.json").read_text(encoding="utf-8"))
    incident["story"] = (case / "story.txt").read_text(encoding="utf-8").strip()
    facts = {k: (str(expected[k]) if expected.get(k) is not None else None) for k in FACT_KEYS}

    narrative, source = write_narrative(facts, incident, FAKE_VICTIM)
    problems = find_invented_facts(narrative, facts_as_text(facts, incident) + "\n" + incident["story"])

    print(f"\n=== {case.name} ({'AI' if source == 'ai' else 'TEMPLATE: AI unavailable'}) ===")
    print(narrative)
    if source != "ai":
        template_cases.append(case.name)
    if problems:
        invented_cases.append(case.name)
        for problem in problems:
            print("   INVENTED:", problem)
    for claim in find_sensitive_claims(narrative):
        print("   CONFIRM WITH VICTIM (says they shared private details):", claim)
        if case.name not in claim_cases:
            claim_cases.append(case.name)
    time.sleep(5)

ai_cases = len(cases) - len(template_cases)
print("\n------------------------------")
print(f"AI narratives checked: {ai_cases}")
print(f"Invented-fact rate:    {len(invented_cases)}/{ai_cases}  {' '.join(invented_cases)}")
print(f"Flagged for victim to confirm (shared private details): {len(claim_cases)}  {' '.join(claim_cases)}")
if template_cases:
    print(f"AI unavailable, template used: {' '.join(template_cases)} (run again later)")
