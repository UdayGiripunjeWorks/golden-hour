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
    for attempt in range(3):
        try:
            response = client.models.generate_content(model=model, contents=contents, config=config)
            break
        except Exception as error:
            busy = "503" in str(error) or "UNAVAILABLE" in str(error)
            if not busy or attempt == 2:
                raise
            time.sleep(3 * (attempt + 1))
    return schema.model_validate_json(response.text)
