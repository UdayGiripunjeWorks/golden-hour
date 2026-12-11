"""
Stage 6: the full evaluation. Runs every stage on every case in test_cases/
and writes results/RESULTS.md (a report) and results/cases/<case>.json.

Metrics (the four from the roadmap, plus the agent's next question):
  1. Field extraction accuracy  (SMS -> masked -> Gemini -> fields)
  2. Invented-fact rate         (complaint narrative from facts + story)
  3. Data-leak rate             (every request this run sent to Gemini)
  4. Scam-type accuracy         (intake agent, first turn on the story)
  5. Correct next question      (a required field that is really missing)

It uses about 3 AI calls per case (about 120 for 40 cases) and is RESUMABLE:
cases already in results/cases/ are skipped, so if the daily limit stops it,
just run it again later. To start fresh, delete the results/ folder.

    python evaluate.py
"""

import json
import time
from collections import Counter
from pathlib import Path

from agent import REQUIRED, AgentState, detect_language, run_turn
from drafts import facts_as_text, find_invented_facts, find_sensitive_claims, write_narrative
from extraction import extract_fields, normalise
from gemini_client import REQUEST_LOG
from masking import VictimInfo, check_for_leaks, mask_text

FAKE_VICTIM = VictimInfo(name="Ramesh Patil", phone="9876543210", account_digits="4821")
FIELDS = ["amount", "date", "payment_type", "reference_number", "recipient_upi_id"]
OUT = Path("results")
CASES_OUT = OUT / "cases"
WAIT = 4   # seconds between AI calls (free tier: 15 per minute)


def same(field, got, expected):
    if expected is None:
        return got in (None, "")
    if got in (None, ""):
        return False
    if field == "amount":
        try:
            return abs(float(normalise(got)) - float(expected)) < 0.01
        except ValueError:
            return False
    if field in ("payment_type", "recipient_upi_id"):
        return got.strip().lower() == str(expected).lower()
    return normalise(got).strip() == str(expected)


def with_retry(function, *args):
    for attempt in range(3):
        try:
            return function(*args)
        except Exception as error:
            message = str(error)
            if "429" in message or "RESOURCE_EXHAUSTED" in message:
                if attempt == 2:
                    raise
                print("   rate limit: waiting 60 s")
                time.sleep(60)
            else:
                raise


def run_case(case: Path) -> dict:
    expected = json.loads((case / "expected.json").read_text(encoding="utf-8"))
    incident = json.loads((case / "incident.json").read_text(encoding="utf-8"))
    sms = (case / "sms.txt").read_text(encoding="utf-8").strip()
    story = (case / "story.txt").read_text(encoding="utf-8").strip()
    result = {"case": case.name, "scam_type_expected": expected["scam_type"]}

    # 1. Extraction
    masked, _ = mask_text(sms, FAKE_VICTIM)
    got = with_retry(extract_fields, masked, FAKE_VICTIM)
    result["fields"] = {f: {"got": got.get(f), "expected": expected.get(f),
                            "ok": same(f, got.get(f), expected.get(f))} for f in FIELDS}
    time.sleep(WAIT)

    # 2. Narrative
    facts = {f: (str(expected[f]) if expected.get(f) is not None else None) for f in FIELDS}
    incident["story"] = story
    narrative, source = write_narrative(facts, incident, FAKE_VICTIM)
    result["narrative"] = narrative
    result["narrative_source"] = source
    result["invented"] = find_invented_facts(narrative, facts_as_text(facts, incident) + "\n" + story
                                             + "\n" + incident.get("links", ""))
    result["sensitive_claims"] = find_sensitive_claims(narrative)
    time.sleep(WAIT)

    # 3. Intake agent, first turn
    state = AgentState(language=detect_language(story), victim=FAKE_VICTIM)
    run_turn(state, story)
    missing_required = [f for f in REQUIRED if f not in state.facts]
    asked = state.asked[0] if state.asked else None
    result["agent"] = {
        "language": state.language,
        "scam_type": state.scam_type,
        "scam_ok": state.scam_type == expected["scam_type"],
        "recorded": {f: v["value"] for f, v in state.facts.items()},
        "asked": asked,
        "question": next((t for s, t in reversed(state.conversation) if s == "agent"), None),
        "question_ok": asked in missing_required and not any("PYTHON" in l or "AI unavailable" in l
                                                               for l in state.log),
        "refused": [l.strip() for l in state.log if "REFUSED" in l],
        "fallback": any("PYTHON" in l or "AI unavailable" in l for l in state.log),
        "ai_calls": state.ai_calls,
    }
    # A recorded amount that differs from the true amount is a wrong fact.
    rec_amount = state.facts.get("amount", {}).get("value")
    result["agent"]["wrong_amount"] = bool(rec_amount) and not same("amount", rec_amount, expected["amount"])
    time.sleep(WAIT)
    return result


def report(results: list, leak_checked: int, leaks: list) -> str:
    n = len(results)
    lines = [f"# Golden Hour evaluation: {n} fake cases", ""]
    lines += ["| Metric | Result |", "|---|---|"]
    for f in FIELDS:
        ok = sum(r["fields"][f]["ok"] for r in results)
        lines.append(f"| Extraction: {f} | {ok}/{n} ({100 * ok / n:.0f}%) |")
    ai_narratives = [r for r in results if r["narrative_source"] == "ai"]
    invented = [r for r in ai_narratives if r["invented"]]
    lines.append(f"| Invented-fact rate (AI narratives) | {len(invented)}/{len(ai_narratives)} |")
    flagged = [r for r in results if r["sensitive_claims"]]
    lines.append(f"| Narratives flagged 'victim shared private details' | {len(flagged)}/{n} |")
    lines.append(f"| Data-leak rate (requests sent this run) | {len(leaks)}/{leak_checked} |")
    scam_ok = sum(r["agent"]["scam_ok"] for r in results)
    lines.append(f"| Scam-type accuracy (agent) | {scam_ok}/{n} ({100 * scam_ok / n:.0f}%) |")
    q_ok = sum(r["agent"]["question_ok"] for r in results)
    lines.append(f"| Correct next question (agent) | {q_ok}/{n} |")
    lines.append(f"| Agent: Python fallback used | {sum(r['agent']['fallback'] for r in results)}/{n} |")
    lines.append(f"| Agent: actions refused by Python | {sum(len(r['agent']['refused']) for r in results)} |")
    lines.append(f"| Agent: wrong amount recorded | {sum(r['agent']['wrong_amount'] for r in results)}/{n} |")

    lines += ["", "## Scam type by category", "", "| Expected | Correct | Agent said instead |", "|---|---|---|"]
    by_type = {}
    for r in results:
        by_type.setdefault(r["scam_type_expected"], []).append(r)
    for t, rs in sorted(by_type.items()):
        wrong = Counter(r["agent"]["scam_type"] for r in rs if not r["agent"]["scam_ok"])
        lines.append(f"| {t} | {sum(r['agent']['scam_ok'] for r in rs)}/{len(rs)} | "
                     + (", ".join(f"{k} x{v}" for k, v in wrong.items()) or "-") + " |")

    lines += ["", "## Failures (write a note under each: what broke, why, what changed)", ""]
    for r in results:
        problems = [f"extraction {f}: got {r['fields'][f]['got']!r}, expected {r['fields'][f]['expected']!r}"
                    for f in FIELDS if not r["fields"][f]["ok"]]
        problems += [f"narrative: {p}" for p in r["invented"]]
        problems += [f"narrative says victim shared details: \"{c}\"" for c in r["sensitive_claims"]]
        if not r["agent"]["scam_ok"]:
            problems.append(f"scam type: {r['agent']['scam_type']} (expected {r['scam_type_expected']})")
        if not r["agent"]["question_ok"]:
            problems.append(f"next question: asked {r['agent']['asked']!r}, recorded {r['agent']['recorded']}")
        if r["agent"]["wrong_amount"]:
            problems.append(f"agent recorded a wrong amount: {r['agent']['recorded'].get('amount')}")
        problems += [f"agent action refused: {x}" for x in r["agent"]["refused"]]
        if problems:
            lines.append(f"### {r['case']}")
            lines += [f"- {p}" for p in problems]
            lines.append("")
    if leaks:
        lines += ["## Data leaks", ""] + [f"- {l}" for l in leaks]
    return "\n".join(lines) + "\n"


def main():
    CASES_OUT.mkdir(parents=True, exist_ok=True)
    log_start = len(REQUEST_LOG.read_text(encoding="utf-8").splitlines()) if REQUEST_LOG.exists() else 0
    cases = sorted(Path("test_cases").glob("case_*"))
    for case in cases:
        out = CASES_OUT / f"{case.name}.json"
        if out.exists():
            continue
        print(f"{case.name} ...")
        try:
            result = run_case(case)
        except Exception as error:
            print(f"   stopped: {error}\nRun again later; finished cases are kept.")
            break
        out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    results = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(CASES_OUT.glob("case_*.json"))]
    sent = REQUEST_LOG.read_text(encoding="utf-8").splitlines()[log_start:] if REQUEST_LOG.exists() else []
    leaks = []
    for line in sent:
        entry = json.loads(line)
        problems = check_for_leaks(entry["contents"], FAKE_VICTIM)
        if problems:
            leaks.append(f"{entry['time']}: " + "; ".join(problems))
    (OUT / "RESULTS.md").write_text(report(results, len(sent), leaks), encoding="utf-8")
    print(f"\n{len(results)}/{len(cases)} cases done. Report: results/RESULTS.md")


if __name__ == "__main__":
    main()
