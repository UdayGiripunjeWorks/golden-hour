"""
Offline tests for evidence.py. Uses a temporary folder, not your real cases/ folder.

    python test_evidence.py
"""

import tempfile
import zipfile
import io
from pathlib import Path

from evidence import build_case, safe_name, sha256_of, verify_case, zip_case

results = []


def check(name, ok):
    results.append(ok)
    print(("ok    " if ok else "FAIL  ") + name)


with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp)
    picture = b"\x89PNG fake screenshot bytes"
    folder = build_case(
        "case_test", {"amount": "15000", "reference_number": "634512789012"},
        screenshots=[("payment.png", picture), ("../../evil name.png", b"x")],
        messages=[("28-11-2026 19:42", "Dear UPI user A/C X4821 debited by 15000")],
        links=["RTO Challan.apk", "https://cybercrime.gov.in"],
        timeline=[("28-11-2026 19:30", "Call about KYC"), ("28-11-2026 19:42", "Paid 15000")],
        base=base,
    )
    report = (folder / "evidence_report.txt").read_text(encoding="utf-8")

    check("folder has the three parts and a report",
          all((folder / s).is_dir() for s in ["payment_screenshots", "sms_and_whatsapp", "suspicious_links"])
          and (folder / "evidence_report.txt").exists())
    check("report lists the SHA-256 of the screenshot", sha256_of(picture) in report)
    check("report has the timeline and the facts", "Call about KYC" in report and "634512789012" in report)
    check("report says a hash does not prove the evidence is genuine", "does not prove" in report)
    check("a file name like ../../evil cannot escape the folder",
          not (base / "evil name.png").exists() and (folder / "payment_screenshots" / "evil_name.png").exists())
    links = (folder / "suspicious_links" / "link_checks.txt").read_text(encoding="utf-8")
    check("link check saved, .apk flagged", "RTO Challan.apk" in links and "possibly suspicious" in links)
    check("untouched folder verifies cleanly", verify_case(folder) == [])

    (folder / "payment_screenshots" / "payment.png").write_bytes(picture + b"edited")
    check("an edited screenshot is detected", any("CHANGED" in p for p in verify_case(folder)))

    names = zipfile.ZipFile(io.BytesIO(zip_case(folder))).namelist()
    check("zip contains the report", "case_test/evidence_report.txt" in names)

check("safe_name keeps normal names", safe_name("RTO Challan.apk") == "RTO_Challan.apk")

print(f"\n{sum(results)}/{len(results)} tests passed")
raise SystemExit(0 if all(results) else 1)
