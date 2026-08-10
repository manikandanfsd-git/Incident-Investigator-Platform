"""Formats critical events and the raw timeline into citable evidence blocks.

Each line carries its source file + line number so Claude can (and must) cite
exactly where a claim came from.
"""

from datetime import datetime

from app.models.critical_event import CriticalEvent
from app.models.log_entry import LogEntry


class EvidenceFormatter:
    def format_critical_events(self, events: list[CriticalEvent]) -> str:
        if not events:
            return "No critical events were automatically detected by the log normalizer."

        lines = []
        for index, event in enumerate(events, start=1):
            timestamp = self._format_timestamp(event.timestamp, event.raw_timestamp)
            entry = (
                f"[{index}] type={event.event_type.value} severity={event.severity.value} "
                f"service={event.service} source={event.source_file}:{event.line_number} time={timestamp}\n"
                f"    message: {event.message}"
            )
            if event.stacktrace:
                entry += f"\n    stacktrace: {event.stacktrace}"
            lines.append(entry)
        return "\n".join(lines)

    def format_timeline(self, timeline: list[LogEntry]) -> str:
        if not timeline:
            return "No timeline entries available."

        lines = []
        for entry in timeline:
            timestamp = self._format_timestamp(entry.timestamp, entry.raw_timestamp)
            lines.append(
                f"{timestamp} [{entry.severity.value}] {entry.service} "
                f"({entry.source_file}:{entry.line_number}) — {entry.message}"
            )
        return "\n".join(lines)

    @staticmethod
    def _format_timestamp(parsed: datetime | None, raw: str | None) -> str:
        if parsed is not None:
            return parsed.isoformat()
        return raw or "unknown-time"
