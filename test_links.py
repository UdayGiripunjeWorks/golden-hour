"""
Offline tests for links.py. Nothing is opened or downloaded.

    python test_links.py
"""

from links import check_link, find_links

CASES = [
    # (link, should it be flagged?)
    ("sbi-yono-pan-update.xyz", True),            # look-alike + risky ending (case_022)
    ("RTO Challan.apk", True),                    # app file (case_024)
    ("Lagnapatrika.apk", True),                   # wedding card APK (case_023)
    ("http://bit.ly/3kYcP9", True),               # shortener
    ("http://103.21.45.9/pay", True),             # IP address
    ("https://mahadiscom-bill-update.online/pay", True),   # look-alike MSEDCL
    ("https://pmkisan-gov.in.ekyc-verify.top", True),       # look-alike + complicated name
    ("https://xn--sbi-fma.com", True),            # punycode
    ("https://www.onlinesbi.sbi/", False),        # official
    ("https://cybercrime.gov.in", False),         # official
    ("https://www.mahadiscom.in/consumer/", False),         # official
    ("https://pmkisan.gov.in", False),            # official
    ("https://hdfcbank-kyc-update.com", True),     # look-alike of a long name
    ("https://www.shortportal.com/help", False),  # contains 'rt' letters but no bank name
]

results = []
for link, should_flag in CASES:
    check = check_link(link)
    flagged = check.verdict == "possibly suspicious"
    ok = flagged == should_flag
    results.append(ok)
    print(("ok    " if ok else "FAIL  ") + f"{link} -> {check.verdict}"
          + (f" ({check.signs[0]})" if check.signs else ""))

found = find_links("Pay now at http://bit.ly/abc or open RTO Challan.apk and PM Kisan.apk. "
                   "Refund to refund.help99@okaxis, see sbi-yono-pan-update.xyz")
ok = ("http://bit.ly/abc" in found and "RTO Challan.apk" in found and "PM Kisan.apk" in found and "sbi-yono-pan-update.xyz" in found
      and not any("okaxis" in f for f in found))
results.append(ok)
print(("ok    " if ok else "FAIL  ") + f"find_links finds links and .apk names, not UPI IDs: {found}")

print(f"\n{sum(results)}/{len(results)} tests passed")
raise SystemExit(0 if all(results) else 1)
