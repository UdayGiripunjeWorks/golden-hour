"""
The ONLY place in Golden Hour that sends anything to Gemini.

Every request passes three gates here:
  1. Leak check: refuse to send if victim data is still in the text (rule 2).
  2. Local log: keep an exact copy of what was sent, for leak_test.py.
  3. Retry: "503 busy" spikes are retried twice before giving up.

The answer must match a Pydantic schema (structured JSON), never free text.
"""

import json
import os
import time
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

from masking import VictimInfo, check_for_leaks

load_dotenv()

REQUEST_LOG = Path("logs") / "api_requests.log"


class LeakError(Exception):
    """Raised when text still contains victim data. Nothing is sent."""


def _log_request(model: str, contents: str) -> None:
    REQUEST_LOG.parent.mkdir(exist_ok=True)
    entry = {"time": datetime.now().isoformat(timespec="seconds"), "model": model, "contents": contents}
    with REQUEST_LOG.open("a", encoding="utf-8") as log:
        log.write(json.dumps(entry, ensure_ascii=False) + "\n")


def ask_gemini(contents: str, schema, victim: VictimInfo | None = None):
    """Send `contents` (already masked) and return an instance of `schema`."""
    problems = check_for_leaks(contents, victim)
    if problems:
        raise LeakError("Not sent, because " + "; ".join(problems))

    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    _log_request(model, contents)

    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=schema,
        temperature=0,  # same input -> same answer, as far as possible
    )
    # Retry short outages: "503 busy" (wait 3 s, then 6 s) and the per-minute limit "429"
    # (wait 10 s, then 20 s). Run 2 of the evaluation lost 3 agent turns to these.
    # If the DAILY limit is used up, the retries fail too and the caller falls back.
    for attempt in range(3):
        try:
            response = client.models.generate_content(model=model, contents=contents, config=config)
            break
        except Exception as error:
            message = str(error)
            busy = "503" in message or "UNAVAILABLE" in message
            per_minute = "429" in message or "RESOURCE_EXHAUSTED" in message
            if not (busy or per_minute) or attempt == 2:
                raise
            time.sleep((10 if per_minute else 3) * (attempt + 1))
    return schema.model_validate_json(response.text)
