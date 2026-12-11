"""
Offline tests for drafts.py: templates and the invented-fact check. No AI.

    python test_drafts.py
"""

from datetime import date

from drafts import NOT_PROVIDED, bank_letter, complaint_sheet, find_invented_facts, find_sensitive_claims

FACTS = {"amount": "15000", "date": "2026-11-28", "bank_or_app": "SBI", "payment_type": "UPI",
         "reference_number": "634512789012", "recipient_upi_id": "kyc.helpdesk@okicici"}
SOURCE = ("Amount (Rs): 15000\nDate of payment: 2026-11-28\nReference No: 634512789012\n"
          "Money sent to UPI ID: kyc.helpdesk@okicici\n"
          "I got a call saying my KYC is pending. I paid 15000 and the number was switched off.")

CHECKS = [
    ("grounded narrative passes",
     find_invented_facts("On 28 November 2026 I paid Rs 15,000 to kyc.helpdesk@okicici. "
                         "The UTR is 634512789012.", SOURCE) == []),
    ("invented amount is caught",
     any("20000" in p for p in find_invented_facts("I paid Rs 20,000.", SOURCE))),
    ("invented time is caught",
     any("42" in p for p in find_invented_facts("It happened at 7:42 pm.", SOURCE))),
    ("invented UPI ID is caught",
     any("other@ybl" in p for p in find_invented_facts("I also paid other@ybl.", SOURCE))),
    ("invented link is caught",
     any("link" in p for p in find_invented_facts("They sent www.fake-kyc.com to me.", SOURCE))),
    ("'criminal' label is caught",
     any("criminal" in p for p in find_invented_facts("The criminal called me.", SOURCE))),
    ("Rs 15000.00 counts as 15000",
     find_invented_facts("I paid Rs 15000.00.", SOURCE) == []),
    ("unknown fields say 'not provided'",
     complaint_sheet({}, {}, {}, "x").count(NOT_PROVIDED) >= 10),
    ("bank letter uses confirmed facts",
     "634512789012" in bank_letter(FACTS, {"name": "Ramesh Patil"}, "x", date(2026, 12, 11))),
    ("'shared the information' is flagged (real AI output, case_009)",
     len(find_sensitive_claims("They asked for my card details and the OTP. "
                               "I followed their instructions and shared the information.")) == 1),
    ("'I provided the OTP' is flagged",
     len(find_sensitive_claims("I provided the OTP to the caller.")) == 1),
    ("being ASKED for the OTP is not flagged",
     find_sensitive_claims("They asked for my card details and the OTP.") == []),
    ("Stage 6: '9.30 वाजता' allows '9:30 PM'",
     find_invented_facts("The message said power would be cut at 9:30 PM.", "रात्री 9.30 वाजता लाईट कापली जाईल") == []),
    ("Stage 6: '10 हजार' allows '10,000'",
     find_invented_facts("Now they are asking for 10,000 more.", "आता ते अजून 10 हजार मागत आहेत") == []),
    ("Stage 6: '10 हजार' does not allow 20,000",
     any("20000" in p for p in find_invented_facts("They asked for 20,000.", "अजून 10 हजार मागत आहेत"))),
    ("Stage 6 run 2: 'I did not give an OTP to anyone' is NOT flagged",
     find_sensitive_claims("I did not give an OTP to anyone.") == []),
    ("'I never shared my PIN, but later I gave the OTP' IS flagged",
     len(find_sensitive_claims("I never shared my PIN, but later I gave the OTP.")) == 1),
    ("bank letter never promises recovery",
     "guarantee" not in bank_letter(FACTS, {}, "x").lower()
     and "will get" not in bank_letter(FACTS, {}, "x").lower()),
]

passed = 0
for name, ok in CHECKS:
    print(("ok    " if ok else "FAIL  ") + name)
    passed += ok
print(f"\n{passed}/{len(CHECKS)} tests passed")
raise SystemExit(0 if passed == len(CHECKS) else 1)
