"""
Golden Hour - Stage 3: read text from a payment screenshot ON THE LAPTOP.

Design rule 2: images never leave the laptop. Tesseract runs locally, and only
the text it finds (after masking) may ever go to Gemini.

If the picture is blurry or dark, we say so and ask for a clearer one,
instead of guessing (review requirement: screenshot quality check).
"""

import os
import shutil
from dataclasses import dataclass

import pytesseract
from PIL import Image, ImageOps

# Find tesseract.exe: on PATH, or in the default install folder.
DEFAULT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
pytesseract.pytesseract.tesseract_cmd = (
    os.getenv("TESSERACT_CMD") or shutil.which("tesseract") or DEFAULT_PATH
)

LANGUAGES = "eng+hin+mar"
MIN_CONFIDENCE = 60   # Tesseract's average confidence (0-100) below this = unclear
MIN_WORDS = 5


@dataclass
class OcrResult:
    text: str
    confidence: float   # average word confidence, 0-100
    word_count: int
    is_clear: bool
    reason: str         # why it is unclear, in plain words ("" if clear)


def prepare(image: Image.Image) -> Image.Image:
    """Grey, upright and big enough: Tesseract reads these much better."""
    image = ImageOps.exif_transpose(image)        # phone photos can be stored sideways
    image = image.convert("L")                     # greyscale
    if image.width < 1000:                         # small screenshots: enlarge 2x
        image = image.resize((image.width * 2, image.height * 2), Image.LANCZOS)
    return image


def read_image(image: Image.Image) -> OcrResult:
    image = prepare(image)

    # Text, line by line, as the user will see it.
    text = pytesseract.image_to_string(image, lang=LANGUAGES).strip()

    # Per-word confidence, to judge whether the picture was readable.
    data = pytesseract.image_to_data(image, lang=LANGUAGES, output_type=pytesseract.Output.DICT)
    scores = [float(c) for c, w in zip(data["conf"], data["text"]) if w.strip() and float(c) >= 0]
    confidence = sum(scores) / len(scores) if scores else 0.0

    if len(scores) < MIN_WORDS:
        return OcrResult(text, confidence, len(scores), False,
                         "Very little text was found. Is this the payment screen?")
    if confidence < MIN_CONFIDENCE:
        return OcrResult(text, confidence, len(scores), False,
                         "The picture is hard to read. Please upload a clearer, uncropped screenshot.")
    return OcrResult(text, confidence, len(scores), True, "")
