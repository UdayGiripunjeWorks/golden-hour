"""
Tests for masking.py. No AI and no internet: run any time with

    python test_masking.py

Each test says what must be HIDDEN and what must be KEPT.
"""

from masking import VictimInfo, check_for_leaks, mask_text, verhoeff_ok


def fake_aadhaar():
    """Build a made-up 12-digit number that passes the Aadhaar checksum."""
    base = "23456789012"
    for last in "0123456789":
        if verhoeff_ok(base + last):
            return base + last


AADHAAR = fake_aadhaar()
TEST_CARD = "4111 1111 1111 1111"     # public test card number, not a real card

TESTS = [
    {
        "name": "SBI SMS",
        "text": "Dear UPI user A/C X4821 debited by 15000.0 on date 28NOV26 trf to KYC HELP DESK "
                "Refno 634512789012 If not u? call 1800111109 for other services-18001234-SBI",
        "hidden": ["X4821"],
        "kept": ["634512789012", "1800111109", "Dear UPI user"],
    },
    {
        "name": "HDFC SMS: scammer's UPI ID kept",
        "text": "Sent Rs.2499.00\nFrom HDFC Bank A/C *4821\nTo refund.help99@okaxis\nOn 02/12/26\n"
                "Ref 634598127734",
        "hidden": ["*4821"],
        "kept": ["refund.help99@okaxis", "634598127734"],
    },
    {
        "name": "ICICI IMPS: scammer's account kept",
        "text": "ICICI Bank Acct XX821 debited for Rs 49,000.00 on 05-Dec-26; IMPS:634009871234 "
                "credited to A/c XX9910.",
        "hidden": ["XX821"],
        "kept": ["XX9910", "634009871234"],
    },
    {
        "name": "Marathi SMS with Devanagari digits",
        "text": "तुमच्या खाते XX४८२१ मधून ₹७,५०० वजा झाले. UPI संदर्भ क्र. ६३४८१२३४५६७८. "
                "प्राप्तकर्ता: customs.officer@paytm",
        "hidden": ["XX4821"],
        "kept": ["634812345678", "customs.officer@paytm"],
    },
    {
        "name": "Hindi SMS",
        "text": "आपके खाते XX4821 से रु. 3,000.00 डेबिट किए गए, UPI रेफ़ 634711223344, "
                "प्राप्तकर्ता investgrowth@ibl. -PNB",
        "hidden": ["XX4821"],
        "kept": ["634711223344", "investgrowth@ibl"],
    },
    {
        "name": "Google Pay screenshot (OCR text, several lines)",
        "text": "Paid to\nKYC Help Desk\nkyc.helpdesk@okicici\n₹15,000\nUPI transaction ID\n"
                "634512789012\nFrom: Uday G (Kotak Bank XX4821)\nuday1999@okkotak\n"
                "Google transaction ID\nCICAgOjk3K2bYQ",
        "hidden": ["XX4821", "uday1999@okkotak"],
        "kept": ["kyc.helpdesk@okicici", "634512789012", "CICAgOjk3K2bYQ"],
    },
    {
        "name": "Victim's own details typed in by the user",
        "victim": VictimInfo(name="Uday Giripunje", phone="98765 43210", upi_id="udayg@oksbi"),
        "text": "Payment from Uday Giripunje (udayg@oksbi) to Scam Shop (scamshop@ybl). "
                "Scammer called from 9123456780. My number is 9876543210.",
        "hidden": ["Uday Giripunje", "udayg@oksbi", "9876543210"],
        "kept": ["scamshop@ybl", "9123456780", "Scam Shop"],
    },
    {
        "name": "Aadhaar, card, email and a name after 'Dear'",
        "text": f"Dear Rahul, your Aadhaar {AADHAAR[:4]} {AADHAAR[4:8]} {AADHAAR[8:]} and card "
                f"{TEST_CARD} are linked. Mail rahul.k@gmail.com. Dear Customer, call 1930.",
        "hidden": ["Rahul", AADHAAR[:4], "4111", "rahul.k@gmail.com"],
        "kept": ["Dear Customer", "1930"],
    },
    {
        "name": "Screenshot text: GPay style, victim name typed in",
        "victim": VictimInfo(name="Ramesh Patil"),
        "text": "Paid to\nKYC Help Desk\nkyc.helpdesk@okicici\nRs 15,000\nUPI transaction ID\n"
                "634512789012\nFrom: Ramesh Patil (Kotak Bank XX4821)\nramesh.p@okkotak",
        "hidden": ["Ramesh", "Patil", "XX4821", "ramesh.p@okkotak"],
        "kept": ["kyc.helpdesk@okicici", "634512789012", "KYC Help Desk"],
    },
    {
        "name": "Screenshot text: bank app IMPS, 'Reference No:' label",
        "text": "Transfer successful\nAmount: Rs 49,000.00\nMode: IMPS\nReference No: 634009871234\n"
                "To account: XX9910 (Sunil Kumar)\nFrom account: XX4821",
        "hidden": ["XX4821"],
        "kept": ["634009871234", "XX9910"],
    },
    {
        "name": "Stage 6: statement-style UPI/DR/<ref>/ narration",
        "text": "A/c XX4821 debited Rs 2,000.00 on 07-12-26 UPI/DR/634906789016/CASHBACK/YESB/cashback.reward@ybl",
        "hidden": ["XX4821"],
        "kept": ["634906789016", "cashback.reward@ybl"],
    },
    {
        "name": "Stage 6: 'RRN:' label and 'IMPS/<ref>/'",
        "text": "Rs.15,000.00 debited from A/c **4821. RRN:634907890127. Also IMPS/634914567894/ to A/c XXXX2290",
        "hidden": ["**4821"],
        "kept": ["634907890127", "634914567894"],
    },
    {
        "name": "Aadhaar without spaces (found by its checksum)",
        "text": f"KYC pending for {AADHAAR}. Update now.",
        "hidden": [AADHAAR],
        "kept": ["KYC pending"],
    },
]


def run():
    failures = 0
    for test in TESTS:
        victim = test.get("victim")
        masked, found = mask_text(test["text"], victim)
        problems = []
        for value in test["hidden"]:
            if value in masked:
                problems.append(f"should be HIDDEN but is visible: {value}")
        for value in test["kept"]:
            if value not in masked:
                problems.append(f"should be KEPT but was removed: {value}")
        for leak in check_for_leaks(masked, victim):
            problems.append(f"leak check: {leak}")

        if problems:
            failures += 1
            print(f"FAIL  {test['name']}")
            for p in problems:
                print("      " + p)
            print("      masked text: " + masked)
        else:
            print(f"ok    {test['name']}")

    print(f"\n{len(TESTS) - failures}/{len(TESTS)} tests passed")
    return failures


if __name__ == "__main__":
    raise SystemExit(1 if run() else 0)
