"""
Amounts written in words, the way people in Maharashtra actually say them:
"35 हजार", "1 लाख", "2.5 लाख", "4.8 lakh", "10 hazar", "20k".

Found by the Stage 6 evaluation: the agent refused 9 correct amounts because
"35 हजार" contains the digits 35, not 35000.
"""

import re

DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")

MULTIPLIERS = {
    "हजार": 1_000, "हज़ार": 1_000, "hazar": 1_000, "hajar": 1_000, "thousand": 1_000, "k": 1_000,
    "लाख": 100_000, "lakh": 100_000, "lakhs": 100_000, "lac": 100_000, "lacs": 100_000,
    "कोटी": 10_000_000, "करोड़": 10_000_000, "करोड": 10_000_000, "crore": 10_000_000, "crores": 10_000_000,
}
SPOKEN = re.compile(r"(\d+(?:\.\d+)?)\s*(" + "|".join(sorted(MULTIPLIERS, key=len, reverse=True)) + r")(?![a-z])",
                    re.IGNORECASE)


def spoken_amounts(text: str) -> set[int]:
    """Every amount written as 'number + हजार/लाख/lakh/...' in the text, as whole rupees."""
    text = (text or "").translate(DEVANAGARI_DIGITS).replace(",", "")
    return {round(float(number) * MULTIPLIERS[word.lower()]) for number, word in SPOKEN.findall(text)}
