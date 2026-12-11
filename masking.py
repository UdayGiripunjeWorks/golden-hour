"""
Golden Hour - Stage 3: hide the VICTIM's personal details before any text
leaves the laptop. Keep the SCAMMER's details, because the complaint needs them.

Design rule 3: "Mask the victim, keep the scammer."

  Masked (victim):  own account numbers, card numbers, Aadhaar, own phone,
                    own UPI ID, own name, email addresses
  Kept (scammer):   the UPI ID / account / phone the money went TO, and
                    transaction references (UTR, Ref no.) - the complaint needs them

Regex alone cannot know a person's name, so the user can also type their own
name, phone, UPI ID and account digits; those are always masked exactly.

Finally, check_for_leaks() scans the masked text again. If anything sensitive
is still there, the text is NOT sent (rule 2: test every path, don't assume).
"""

import re
from dataclasses import dataclass

DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")


@dataclass
class VictimInfo:
    """What the victim tells us about themselves. Kept only on the laptop."""
    name: str = ""
    phone: str = ""
    upi_id: str = ""
    account_digits: str = ""   # last 4 or more digits of their own account


# ---------------------------------------------------------------------------
# Patterns
# ---------------------------------------------------------------------------

# Labels in front of transaction references. Numbers right after these are KEPT.
REFERENCE_LABEL = re.compile(
    r"(?i)\b(utr|rrn|ref(?:erence)?|refno|upi\s*ref|transaction\s*id|txn\s*id|imps|neft|rtgs"
    r"|upi/(?:dr|cr|p2m|p2a)|संदर्भ\s*क्र|रेफ़?)(?:\s*(?:no|number|id)\b)?\.?\s*[:#\-/]?\s*"
    r"(?=[A-Za-z]*\d)([A-Za-z0-9]{8,22})"
)
# (Stage 6 added "rrn", "upi/dr/..." and "/" as a separator: real formats that hid the UTR.)

# Words that mean "the money went TO this" (scammer side) or "FROM this" (victim side).
TO_WORDS = re.compile(r"(?i)(\bto\b|credited to|paid to|beneficiary|प्राप्तकर्ता|को\b|ला\b)")
FROM_WORDS = re.compile(r"(?i)(\bfrom\b|debited from|your|मधून|से\b|आपके|तुमच्या)")

CARD = re.compile(r"\b(?:\d[ -]?){12,18}\d\b")                 # 13-19 digits
AADHAAR = re.compile(r"\b\d{4}[ -]?\d{4}[ -]?\d{4}\b")         # 12 digits, often 4-4-4
MASKED_ACCOUNT = re.compile(r"(?i)(?:a/?c|acct|account|खाते|खाता)?\s*(?:no\.?\s*)?([X*]{1,}\d{3,6})\b")
CARD_ENDING = re.compile(r"(?i)ending\s+(?:with\s+)?(\d{4})")
LONG_NUMBER = re.compile(r"\b\d{9,18}\b")                       # plain account numbers
PHONE = re.compile(r"(?:\+91[ -]?)?\b[6-9]\d{4}[ -]?\d{5}\b")
UPI_ID = re.compile(r"\b[a-zA-Z0-9._-]{2,256}@[a-zA-Z]{2,64}\b(?!\.)")
EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b")
GREETING_NAME = re.compile(r"(?i)\b(?:dear|hi|hello|प्रिय|नमस्कार)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)")
NOT_NAMES = {"customer", "user", "upi", "sir", "madam", "cardholder", "member"}


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def luhn_ok(digits: str) -> bool:
    """Card numbers pass the Luhn checksum; random numbers usually don't."""
    total = 0
    for i, ch in enumerate(reversed(digits)):
        n = int(ch)
        if i % 2 == 1:
            n = n * 2 - 9 if n > 4 else n * 2
        total += n
    return total % 10 == 0


# Verhoeff tables: every real Aadhaar number passes this checksum.
_D = [[0,1,2,3,4,5,6,7,8,9],[1,2,3,4,0,6,7,8,9,5],[2,3,4,0,1,7,8,9,5,6],[3,4,0,1,2,8,9,5,6,7],
      [4,0,1,2,3,9,5,6,7,8],[5,9,8,7,6,0,4,3,2,1],[6,5,9,8,7,1,0,4,3,2],[7,6,5,9,8,2,1,0,4,3],
      [8,7,6,5,9,3,2,1,0,4],[9,8,7,6,5,4,3,2,1,0]]
_P = [[0,1,2,3,4,5,6,7,8,9],[1,5,7,6,2,8,3,0,9,4],[5,8,0,3,7,9,6,1,4,2],[8,9,1,6,0,4,3,5,2,7],
      [9,4,5,3,1,2,6,8,7,0],[4,2,8,6,5,7,3,9,0,1],[2,7,9,3,8,0,6,4,1,5],[7,0,4,6,9,1,3,2,5,8]]


def verhoeff_ok(digits: str) -> bool:
    check = 0
    for i, ch in enumerate(reversed(digits)):
        check = _D[check][_P[i % 8][int(ch)]]
    return check == 0


def digits_only(text: str) -> str:
    return re.sub(r"\D", "", text)


def _line_before(text: str, start: int) -> str:
    """The part of the same line that comes before position `start`."""
    line_start = text.rfind("\n", 0, start) + 1
    return text[line_start:start]


# ---------------------------------------------------------------------------
# Masking
# ---------------------------------------------------------------------------

class _Masker:
    """Collects which parts of the text to replace, without overlaps."""

    def __init__(self, text):
        self.text = text
        self.protected = []   # spans we must keep (references)
        self.spans = []       # (start, end, label)

    def _overlaps(self, start, end, spans):
        return any(start < e and s < end for s, e, *_ in spans)

    def protect(self, start, end):
        self.protected.append((start, end))

    def add(self, start, end, label):
        if self._overlaps(start, end, self.protected) or self._overlaps(start, end, self.spans):
            return
        self.spans.append((start, end, label))

    def result(self):
        counts, found, out, last = {}, [], [], 0
        self.mapping = {}   # placeholder -> original; stays on the laptop
        for start, end, label in sorted(self.spans):
            counts[label] = counts.get(label, 0) + 1
            placeholder = f"[{label}_{counts[label]}]"
            found.append((label, placeholder))
            self.mapping[placeholder] = self.text[start:end]
            out.append(self.text[last:start])
            out.append(placeholder)
            last = end
        out.append(self.text[last:])
        return "".join(out), found


def mask_text(text: str, victim: VictimInfo | None = None, return_mapping: bool = False):
    """
    Return (masked_text, found), where found lists (kind, placeholder) for
    everything that was hidden.

    With return_mapping=True, also return {placeholder: original}, so text that
    comes BACK from the AI can be filled in again on the laptop (see unmask).
    The mapping must never be sent anywhere.
    """
    victim = victim or VictimInfo()
    text = text.translate(DEVANAGARI_DIGITS)
    m = _Masker(text)

    # 1. Protect transaction references: they are needed in the complaint.
    for match in REFERENCE_LABEL.finditer(text):
        if any(ch.isdigit() for ch in match.group(2)):
            m.protect(*match.span(2))

    # 2. UPI IDs: masked on the victim's side ("from ..."), kept when money went TO it.
    #    Done before names, so "ramesh" inside ramesh.p@okkotak is not cut in half.
    for match in UPI_ID.finditer(text):
        before = text[max(0, match.start() - 50):match.start()]   # can include the line above
        if FROM_WORDS.search(before) and not TO_WORDS.search(before[-15:]):
            m.add(*match.span(), "UPI_ID")

    # 3. Everything the victim told us about themselves: always masked.
    if victim.upi_id.strip():
        for match in re.finditer(re.escape(victim.upi_id.strip()), text, re.IGNORECASE):
            m.add(*match.span(), "UPI_ID")
    if victim.name.strip():
        parts = [victim.name.strip()] + [p for p in victim.name.split() if len(p) >= 3]
        for part in parts:
            # \b = whole words only, so "Uday" does not match inside "Udaypur".
            for match in re.finditer(r"\b" + re.escape(part) + r"\b", text, re.IGNORECASE):
                m.add(*match.span(), "NAME")
    own_phone = digits_only(victim.phone)[-10:]
    if len(own_phone) == 10:
        for match in PHONE.finditer(text):
            if digits_only(match.group())[-10:] == own_phone:
                m.add(*match.span(), "PHONE")
    own_digits = digits_only(victim.account_digits)
    if len(own_digits) >= 4:
        for match in re.finditer(r"[X*]*" + re.escape(own_digits), text):
            m.add(*match.span(), "ACCOUNT")

    # 4. Card numbers (Luhn) and Aadhaar (Verhoeff, or written 4-4-4, or labelled).
    for match in CARD.finditer(text):
        if luhn_ok(digits_only(match.group())):
            m.add(*match.span(), "CARD")
    for match in AADHAAR.finditer(text):
        number = digits_only(match.group())
        labelled = re.search(r"(?i)(aadhaar|aadhar|आधार|uid)", _line_before(text, match.start()))
        spaced = " " in match.group() or "-" in match.group()
        if labelled or spaced or verhoeff_ok(number):
            m.add(*match.span(), "AADHAAR")

    # 5. Account numbers: the victim's are masked, the one money went TO is kept.
    for pattern in (MASKED_ACCOUNT, CARD_ENDING, LONG_NUMBER):
        for match in pattern.finditer(text):
            span = match.span(1) if pattern.groups else match.span()
            value = text[span[0]:span[1]]
            if pattern is LONG_NUMBER and value.startswith(("1800", "1860")):
                continue   # bank helpline numbers, not personal
            if pattern is LONG_NUMBER and PHONE.fullmatch(value):
                continue   # a mobile number, handled in step 6
            before = text[max(0, span[0] - 30):span[0]]
            if TO_WORDS.search(before) and not FROM_WORDS.search(before[-15:]):
                continue   # scammer's account: keep it
            m.add(*span, "ACCOUNT")

    # 6. Phone numbers next to "your mobile" are the victim's.
    for match in PHONE.finditer(text):
        before = text[max(0, match.start() - 30):match.start()]
        if re.search(r"(?i)(your|registered|मोबाईल|मोबाइल)", before):
            m.add(*match.span(), "PHONE")

    # 7. Email addresses, and names after "Dear ..." / "प्रिय ...".
    for match in EMAIL.finditer(text):
        m.add(*match.span(), "EMAIL")
    for match in GREETING_NAME.finditer(text):
        if match.group(1).split()[0].lower() not in NOT_NAMES:
            m.add(*match.span(1), "NAME")

    masked, found = m.result()
    if return_mapping:
        return masked, found, m.mapping
    return masked, found


def unmask(text: str, mapping: dict) -> str:
    """Put the original values back into text, on the laptop only."""
    for placeholder, original in mapping.items():
        text = text.replace(placeholder, original)
    return text


# ---------------------------------------------------------------------------
# Leak check: run on the masked text right before it is sent anywhere.
# ---------------------------------------------------------------------------

def check_for_leaks(masked_text: str, victim: VictimInfo | None = None) -> list[str]:
    """Return a list of problems. An empty list means the text is safe to send."""
    victim = victim or VictimInfo()
    text = masked_text.translate(DEVANAGARI_DIGITS)
    lowered = text.lower()
    problems = []

    if victim.name.strip() and victim.name.strip().lower() in lowered:
        problems.append("victim's name is still visible")
    if victim.upi_id.strip() and victim.upi_id.strip().lower() in lowered:
        problems.append("victim's UPI ID is still visible")
    own_phone = digits_only(victim.phone)[-10:]
    if len(own_phone) == 10 and own_phone in digits_only(text):
        problems.append("victim's phone number is still visible")
    own_digits = digits_only(victim.account_digits)
    if len(own_digits) >= 4 and re.search(r"(?<!\d)" + own_digits + r"(?!\d)", text):
        problems.append("victim's account digits are still visible")

    # Anything that still looks like a card or an Aadhaar number, outside a reference.
    protected = [m.span(2) for m in REFERENCE_LABEL.finditer(text)]

    def is_protected(match):
        return any(s <= match.start() and match.end() <= e for s, e in protected)

    for match in CARD.finditer(text):
        if luhn_ok(digits_only(match.group())) and not is_protected(match):
            problems.append("something that looks like a card number is still visible")
    for match in AADHAAR.finditer(text):
        if (" " in match.group() or verhoeff_ok(digits_only(match.group()))) and not is_protected(match):
            problems.append("something that looks like an Aadhaar number is still visible")
    if EMAIL.search(text):
        problems.append("an email address is still visible")
    return sorted(set(problems))
