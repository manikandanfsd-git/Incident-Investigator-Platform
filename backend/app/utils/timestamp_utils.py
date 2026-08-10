"""Timestamp extraction and normalization helpers.

Pure, deterministic, regex-driven — no AI involved anywhere in this module.
"""

import re
from datetime import datetime, timezone

# Each pattern captures the raw timestamp text as group 1, followed by the
# strptime format(s) to try against it. Ordered from most to least specific
# to reduce false positives.
_TIMESTAMP_PATTERNS: list[tuple[re.Pattern, list[str]]] = [
    # 2026-08-01T10:15:30.123Z or +00:00
    (
        re.compile(r"(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:?\d{2})?)"),
        [
            "%Y-%m-%dT%H:%M:%S.%fZ",
            "%Y-%m-%dT%H:%M:%SZ",
            "%Y-%m-%dT%H:%M:%S.%f%z",
            "%Y-%m-%dT%H:%M:%S%z",
            "%Y-%m-%dT%H:%M:%S.%f",
            "%Y-%m-%dT%H:%M:%S",
        ],
    ),
    # 2026-08-01 10:15:30,123 or 2026-08-01 10:15:30.123
    (
        re.compile(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}(?:[.,]\d+)?)"),
        ["%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S,%f", "%Y-%m-%d %H:%M:%S"],
    ),
    # nginx: 10/Aug/2026:14:23:01 +0000
    (
        re.compile(r"(\d{2}/[A-Za-z]{3}/\d{4}:\d{2}:\d{2}:\d{2} [+-]\d{4})"),
        ["%d/%b/%Y:%H:%M:%S %z"],
    ),
    # syslog: Aug 10 14:23:01
    (
        re.compile(r"([A-Za-z]{3}\s+\d{1,2} \d{2}:\d{2}:\d{2})"),
        ["%b %d %H:%M:%S"],
    ),
]


def extract_timestamp(line: str, default_year: int | None = None) -> tuple[datetime | None, str | None]:
    """Find and parse the first timestamp-looking substring in a log line.

    Returns (parsed_datetime_or_None, raw_matched_text_or_None).
    """
    for pattern, formats in _TIMESTAMP_PATTERNS:
        match = pattern.search(line)
        if not match:
            continue
        raw = match.group(1)
        for fmt in formats:
            try:
                normalized = raw.replace("Z", "+0000") if fmt.endswith("%z") and raw.endswith("Z") else raw
                parsed = datetime.strptime(normalized, fmt)
                if parsed.tzinfo is None:
                    if "%Y" not in fmt:
                        parsed = parsed.replace(year=default_year or datetime.now(timezone.utc).year)
                    parsed = parsed.replace(tzinfo=timezone.utc)
                return parsed, raw
            except ValueError:
                continue
        return None, raw
    return None, None
