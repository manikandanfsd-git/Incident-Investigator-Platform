"""Merges log entries from multiple sources into one chronological timeline."""

from app.models.log_entry import LogEntry


class TimelineService:
    def build_timeline(self, entries: list[LogEntry]) -> list[LogEntry]:
        return sorted(entries, key=lambda entry: entry.sort_key())
