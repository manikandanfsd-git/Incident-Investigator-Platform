"""Flags log entries matching known critical-incident signatures.

Pure regex matching against a fixed pattern table — never AI-driven.
"""

import re

from app.core.constants import CRITICAL_EVENT_PATTERNS, CriticalEventType, LogSeverity
from app.models.critical_event import CriticalEvent
from app.models.log_entry import LogEntry

_SEVERITY_ALWAYS_CRITICAL = {LogSeverity.ERROR, LogSeverity.FATAL}

_COMPILED_PATTERNS: dict[str, list[re.Pattern]] = {
    event_type: [re.compile(pattern, re.IGNORECASE) for pattern in patterns]
    for event_type, patterns in CRITICAL_EVENT_PATTERNS.items()
}


class CriticalEventExtractor:
    def extract(self, entries: list[LogEntry]) -> list[CriticalEvent]:
        critical_events: list[CriticalEvent] = []

        for entry in entries:
            haystack = f"{entry.message} {entry.stacktrace or ''}"
            matched_types = self._matching_event_types(haystack)

            if not matched_types and entry.severity not in _SEVERITY_ALWAYS_CRITICAL:
                continue

            for event_type in matched_types or self._fallback_event_type(entry):
                critical_events.append(
                    CriticalEvent(
                        event_type=event_type,
                        timestamp=entry.timestamp,
                        raw_timestamp=entry.raw_timestamp,
                        severity=entry.severity,
                        service=entry.service,
                        message=entry.message,
                        stacktrace=entry.stacktrace,
                        source_file=entry.source_file,
                        line_number=entry.line_number,
                    )
                )

        return critical_events

    @staticmethod
    def _matching_event_types(text: str) -> list[CriticalEventType]:
        matched = []
        for event_type, patterns in _COMPILED_PATTERNS.items():
            if any(pattern.search(text) for pattern in patterns):
                matched.append(CriticalEventType(event_type))
        return matched

    @staticmethod
    def _fallback_event_type(entry: LogEntry) -> list[CriticalEventType]:
        # ERROR/FATAL entries with no specific pattern match still matter —
        # classify generically as an exception-level event.
        return [CriticalEventType.EXCEPTION]
