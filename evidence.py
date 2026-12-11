"""
Golden Hour - Stage 7: the evidence folder.

Everything the victim collects goes into ONE folder on the laptop, never uploaded:

    cases/<case id>/
        payment_screenshots/   original screenshot files
        sms_and_whatsapp/      original message text, with when it was received
        suspicious_links/      each link and its (passive) check result
        evidence_report.txt    timeline, transaction details, and a SHA-256 hash of every file

A SHA-256 hash is a fingerprint of a file: change one pixel or one letter and the
hash changes completely. It shows a file has not changed SINCE IT WAS SAVED.
It does NOT prove the evidence is genuine (review requirement).

cases/ is listed in .gitignore, so real evidence can never reach GitHub.
"""

import hashlib
import io
import re
import zipfile
from datetime import datetime
from pathlib import Path

from links import check_link

CASES_DIR = Path("cases")
SUBFOLDERS = ["payment_screenshots", "sms_and_whatsapp", "suspicious_links"]


def sha256_of(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def safe_name(name: str) -> str:
    """Keep file names simple and safe: letters, digits, dot, dash, underscore."""
    name = Path(name).name                      # never allow folders like ../../
    return re.sub(r"[^\w.\-]", "_", name)[:80] or "file"


def new_case_id(now: datetime | None = None) -> str:
    return "case_" + (now or datetime.now()).strftime("%Y%m%d_%H%M%S")


def build_case(case_id: str, facts: dict, screenshots: list, messages: list, links: list,
               timeline: list, base: Path = CASES_DIR) -> Path:
    """
    Write the evidence folder and return its path.
      facts:       {field: value} confirmed transaction details
      screenshots: [(file name, bytes)]
      messages:    [(when received, text)]
      links:       [link text]
      timeline:    [(when, what happened)]
    """
    folder = base / safe_name(case_id)
    for sub in SUBFOLDERS:
        (folder / sub).mkdir(parents=True, exist_ok=True)
    hashes = []   # (relative path, sha256)

    for name, data in screenshots:
        path = folder / "payment_screenshots" / safe_name(name)
        if path.exists():                       # never overwrite an original
            path = path.with_name(path.stem + "_" + sha256_of(data)[:8] + path.suffix)
        path.write_bytes(data)
        hashes.append((path.relative_to(folder).as_posix(), sha256_of(data)))

    for number, (received, text) in enumerate(messages, start=1):
        data = f"Received: {received or 'not provided'}\n\n{text}\n".encode("utf-8")
        path = folder / "sms_and_whatsapp" / f"message_{number:02d}.txt"
        path.write_bytes(data)
        hashes.append((path.relative_to(folder).as_posix(), sha256_of(data)))

    link_lines = []
    for link in links:
        check = check_link(link)
        link_lines.append(f"- {link}\n  Result: {check.verdict}"
                          + "".join(f"\n  * {sign}" for sign in check.signs))
    data = ("Links were checked WITHOUT opening them. 'No warning signs found' does not mean safe.\n\n"
            + ("\n".join(link_lines) or "No links given.") + "\n").encode("utf-8")
    path = folder / "suspicious_links" / "link_checks.txt"
    path.write_bytes(data)
    hashes.append((path.relative_to(folder).as_posix(), sha256_of(data)))

    report = make_report(case_id, facts, timeline, hashes)
    (folder / "evidence_report.txt").write_text(report, encoding="utf-8")
    return folder


def make_report(case_id: str, facts: dict, timeline: list, hashes: list) -> str:
    labels = {"amount": "Amount (Rs)", "date": "Date", "bank_or_app": "Bank / app",
              "payment_type": "Payment type", "reference_number": "Reference / UTR",
              "recipient_upi_id": "Money sent to UPI ID", "recipient_name": "Money sent to (name)",
              "recipient_account": "Money sent to account"}
    lines = [f"EVIDENCE REPORT: {case_id}",
             f"Made on: {datetime.now().strftime('%d-%m-%Y %H:%M')}",
             "", "TRANSACTION DETAILS (confirmed by the victim)"]
    lines += [f"  {labels.get(k, k)}: {v}" for k, v in facts.items() if v] or ["  none"]
    lines += ["", "TIMELINE"]
    lines += [f"  {when or 'time not known'}: {what}" for when, what in timeline if what] or ["  none"]
    lines += ["", "FILES AND THEIR SHA-256 FINGERPRINTS",
              "  A fingerprint shows a file has not changed since this report was made.",
              "  It does not prove that the evidence is genuine.", ""]
    lines += [f"  {path}\n    {digest}" for path, digest in hashes] or ["  none"]
    return "\n".join(lines) + "\n"


def verify_case(folder: Path) -> list:
    """Re-compute every fingerprint in the report. Returns the files that changed or are missing."""
    report = (folder / "evidence_report.txt").read_text(encoding="utf-8")
    problems = []
    for path, digest in re.findall(r"^  (\S+)\n    ([0-9a-f]{64})$", report, re.MULTILINE):
        file = folder / path
        if not file.exists():
            problems.append(f"{path}: missing")
        elif sha256_of(file.read_bytes()) != digest:
            problems.append(f"{path}: CHANGED since the report was made")
    return problems


def zip_case(folder: Path) -> bytes:
    """The whole evidence folder as a .zip, to download or hand to the police on a pen drive."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for file in sorted(folder.rglob("*")):
            if file.is_file():
                archive.write(file, file.relative_to(folder.parent).as_posix())
    return buffer.getvalue()
