"""Extracts a JSON object from a raw LLM text response.

Even with strict prompting, models occasionally wrap JSON in markdown fences
or add stray whitespace — this makes response parsing tolerant of that
without being tolerant of genuinely malformed content.
"""

import json
import re

_CODE_FENCE_PATTERN = re.compile(r"^```(?:json)?\s*|\s*```$", re.MULTILINE)


def extract_json_object(text: str) -> dict:
    stripped = _CODE_FENCE_PATTERN.sub("", text.strip()).strip()

    try:
        return json.loads(stripped)
    except json.JSONDecodeError:
        pass

    start = stripped.find("{")
    end = stripped.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("No JSON object found in the response text.")

    return json.loads(stripped[start : end + 1])
