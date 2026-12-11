"""
Stage 5 test: does the agent pick the right scam type and the right NEXT question?

For each fake case, the agent gets only the victim's story (an incomplete report),
and takes its first turn. We check:
  - scam type:      does it match expected.json?
  - next question:  is it about a REQUIRED field that is really still missing?
                    (asking for something already said, or something unimportant, is wrong)
  - asked by:       the AI, or Python's fixed fallback (a fallback means the AI failed)
  - refused:        how many AI actions Python had to refuse

Goal from the roadmap: correct next question on 10 incomplete reports.

    python check_intake.py
"""

import json
import time
from pathlib import Path

from agent import REQUIRED, AgentState, detect_language, run_turn
from masking import VictimInfo

FAKE_VICTIM = VictimInfo(name="Ramesh Patil", phone="9876543210", account_digits="4821")
cases = sorted(Path("test_cases").glob("case_*"))
type_ok, question_ok, fallbacks, refused_total = 0, 0, 0, 0

for case in cases:
    expected = json.loads((case / "expected.json").read_text(encoding="utf-8"))
    story = (case / "story.txt").read_text(encoding="utf-8").strip()
    state = AgentState(language=detect_language(story), victim=FAKE_VICTIM)
    run_turn(state, story)

    asked = state.asked[0] if state.asked else None
    missing_required = [f for f in REQUIRED if f not in state.facts]
    by_python = any("PYTHON" in line or "AI unavailable" in line for line in state.log)
    refused = sum("REFUSED" in line for line in state.log)

    good_type = state.scam_type == expected["scam_type"]
    good_question = asked in missing_required and not by_python
    type_ok += good_type
    question_ok += good_question
    fallbacks += by_python
    refused_total += refused

    print(f"\n=== {case.name} [{state.language}] ===")
    print(f"scam type: {state.scam_type} (expected {expected['scam_type']}) {'ok' if good_type else 'WRONG'}")
    print(f"recorded:  " + ", ".join(f"{f}={v['value']}" for f, v in state.facts.items()))
    print(f"asked:     {asked} {'ok' if good_question else 'WRONG'}{' (Python fallback)' if by_python else ''}")
    question = [t for s, t in state.conversation if s == "agent"]
    print(f"question:  {question[-1] if question else '-'}")
    for line in state.log:
        if "REFUSED" in line:
            print("   " + line.strip())
    time.sleep(5)

n = len(cases)
print("\n------------------------------")
print(f"Scam-type accuracy:       {type_ok}/{n}")
print(f"Correct next question:    {question_ok}/{n}")
print(f"Python fallback used:     {fallbacks}/{n}")
print(f"AI actions refused:       {refused_total}")
