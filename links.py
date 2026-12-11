"""
Golden Hour - Stage 7: passive link checks.

Design rule 9: links are only ever "possibly suspicious". This file NEVER opens
a link, downloads a file or looks anything up online. It only reads the text of
the link and looks for warning signs that scam links commonly have.

"No warning signs found" does NOT mean a link is safe.
"""

import re
from dataclasses import dataclass
from urllib.parse import unquote, urlsplit

SHORTENERS = {"bit.ly", "tinyurl.com", "cutt.ly", "is.gd", "t.ly", "rb.gy", "shorturl.at", "tiny.cc",
              "ow.ly", "rebrand.ly", "t.co", "goo.gl", "s.id", "shorturl.asia", "bitly.com"}
RISKY_ENDINGS = {"xyz", "top", "click", "link", "online", "site", "live", "buzz", "rest", "icu",
                 "cyou", "shop", "monster", "loan", "win", "vip", "apk"}

# Real websites of names scammers copy. A link that uses one of these names but is NOT
# on the real website (or a sub-page of it) is a look-alike.
OFFICIAL = {
    "sbi": ["sbi.co.in", "onlinesbi.sbi", "sbi.bank.in", "sbicard.com"],
    "hdfc": ["hdfcbank.com", "hdfc.bank.in"],
    "icici": ["icicibank.com", "icici.bank.in"],
    "axis": ["axisbank.com", "axis.bank.in"],
    "kotak": ["kotak.com", "kotak.bank.in"],
    "paytm": ["paytm.com"],
    "phonepe": ["phonepe.com"],
    "googlepay": ["pay.google.com"],
    "yono": ["sbi.co.in", "onlinesbi.sbi", "sbi.bank.in"],
    "msedcl": ["mahadiscom.in"], "mahadiscom": ["mahadiscom.in"], "mahavitaran": ["mahadiscom.in"],
    "parivahan": ["parivahan.gov.in"], "echallan": ["parivahan.gov.in"], "rto": ["parivahan.gov.in"],
    "pmkisan": ["pmkisan.gov.in"], "kisan": ["pmkisan.gov.in"],
    "ladkibahin": ["ladakibahin.maharashtra.gov.in"],
    "aadhaar": ["uidai.gov.in"], "uidai": ["uidai.gov.in"],
    "incometax": ["incometax.gov.in"], "npci": ["npci.org.in"], "rbi": ["rbi.org.in"],
    "cybercrime": ["cybercrime.gov.in"], "fedex": ["fedex.com"], "indiapost": ["indiapost.gov.in"],
}

URL_IN_TEXT = re.compile(
    r"(?i)\b(?:https?://|www\.)[^\s<>\"']+"           # full links
    r"|\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|in|net|org|xyz|top|click|link|online|site|live|"
    r"info|co|me|app|shop|vip|loan|icu|buzz)\b(?:/[^\s<>\"']*)?"   # bare domains
)


@dataclass
class LinkCheck:
    link: str
    signs: list          # warning signs found, in plain words
    verdict: str         # "possibly suspicious" or "no warning signs found"


def find_links(text: str) -> list:
    """Links, bare domains and .apk file names in a message. UPI IDs are not links."""
    found = []
    for match in URL_IN_TEXT.finditer(text or ""):
        link = match.group().rstrip(".,;:)")
        if "@" in text[max(0, match.start() - 1):match.start()]:   # part of a UPI ID or email
            continue
        if link not in found:
            found.append(link)
    # App files, including names with spaces like 'RTO Challan.apk' or 'PM Kisan.apk'
    # (up to three capitalised words before the last one).
    for match in re.finditer(r"(?:\b[A-Z][\w-]*\s){0,3}[\w-]+\.apk\b", text or ""):
        name = match.group().strip()
        if name not in found:
            found.append(name)
    return found


def _host(link: str) -> str:
    raw = link if re.match(r"(?i)^https?://", link) else "http://" + link
    try:
        return (urlsplit(raw).hostname or "").lower()
    except ValueError:
        return ""


def _is_on(host: str, domain: str) -> bool:
    return host == domain or host.endswith("." + domain)


def check_link(link: str) -> LinkCheck:
    signs = []
    lowered = link.lower()

    if lowered.endswith(".apk") or ".apk?" in lowered or ".apk/" in lowered:
        signs.append("it is an app file (.apk). Banks, RTO, MSEDCL and the government never send apps on WhatsApp or SMS")
    host = _host(link)
    if host:
        if host in SHORTENERS:
            signs.append("it is a shortened link, which hides where it really goes")
        if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host):
            signs.append("it uses a number (IP address) instead of a website name")
        if host.startswith("xn--") or ".xn--" in host or any(ord(ch) > 127 for ch in host):
            signs.append("the website name has unusual characters that can imitate a real name")
        ending = host.rsplit(".", 1)[-1]
        if ending in RISKY_ENDINGS:
            signs.append(f"it ends in '.{ending}', an ending often used by short-lived scam sites")
        if host.count("-") >= 2 or host.count(".") >= 4:
            signs.append("the website name is long and complicated, a common trick to look official")
        compact = host.replace("-", "").replace(".", "")
        parts = re.split(r"[.-]", host)
        for name, domains in OFFICIAL.items():
            # Short names (sbi, rto, rbi) must be a whole part of the name, so that
            # "portal" or "shorturl" do not match; longer names may appear inside a word.
            used = name in parts if len(name) <= 3 else name in compact
            if used and not any(_is_on(host, d) for d in domains):
                signs.append(f"it uses the name '{name}' but it is NOT the official website ({domains[0]})")
                break
    if "@" in link.split("?")[0] and re.match(r"(?i)^https?://", link):
        signs.append("it contains '@', which can hide the real website")
    if "%" in link and unquote(link) != link:
        signs.append("part of the link is encoded (%..), which can hide what it contains")
    if lowered.startswith("http://"):
        signs.append("it is not a secure (https) link")

    verdict = "possibly suspicious" if signs else "no warning signs found"
    return LinkCheck(link=link, signs=signs, verdict=verdict)
