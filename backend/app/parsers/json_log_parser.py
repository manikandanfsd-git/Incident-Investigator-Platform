"""Parser for .json log files.

Supports two common shapes:
  1. A JSON array of log objects: [{...}, {...}]
  2. NDJSON / JSON-lines: one JSON object per line

Recognizes a flexible set of common key aliases (timestamp/time/@timestamp,
level/severity, service/logGroup/source, message/msg, stack/exception).
"""

import json

from app.core.constants import LogSeverity
from app.models.log_entry import LogEntry
from app.parsers.base import LogParser
from app.utils.file_validation import derive_service_name
from app.utils.timestamp_utils import extract_timestamp

_TIMESTAMP_KEYS = ("timestamp", "time", "@timestamp", "ts", "eventTime")
_SEVERITY_KEYS = ("level", "severity", "logLevel", "levelname")
_SERVICE_KEYS = ("service", "logGroup", "source", "component", "logger", "logStream")
_MESSAGE_KEYS = ("message", "msg", "log", "text")
_STACKTRACE_KEYS = ("stacktrace", "stack", "exception", "trace")

_SEVERITY_ALIASES = {
    "TRACE": LogSeverity.TRACE,
    "DEBUG": LogSeverity.DEBUG,
    "INFO": LogSeverity.INFO,
    "WARN": LogSeverity.WARN,
    "WARNING": LogSeverity.WARN,
    "ERROR": LogSeverity.ERROR,
    "FATAL": LogSeverity.FATAL,
    "CRITICAL": LogSeverity.FATAL,
}


class JsonLogParser(LogParser):
    def parse(self, filename: str, content: str) -> list[LogEntry]:
        default_service = derive_service_name(filename)
        records = self._load_records(content)

        entries: list[LogEntry] = []
        for line_number, record in enumerate(records, start=1):
            if not isinstance(record, dict):
                continue
            entries.append(self._to_log_entry(record, filename, line_number, default_service))
        return entries

    @staticmethod
    def _load_records(content: str) -> list[dict]:
        stripped = content.strip()
        if not stripped:
            return []

        try:
            parsed = json.loads(stripped)
            if isinstance(parsed, list):
                return parsed
            if isinstance(parsed, dict):
                for key in ("events", "logs", "entries", "records"):
                    if isinstance(parsed.get(key), list):
                        return parsed[key]
                return [parsed]
        except json.JSONDecodeError:
            pass

        records: list[dict] = []
        for line in stripped.splitlines():
            line = line.strip().rstrip(",")
            if not line or line in ("[", "]"):
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return records

    def _to_log_entry(self, record: dict, filename: str, line_number: int, default_service: str) -> LogEntry:
        raw_timestamp_value = self._first_present(record, _TIMESTAMP_KEYS)
        timestamp, raw_timestamp = self._resolve_timestamp(raw_timestamp_value)

        severity_value = self._first_present(record, _SEVERITY_KEYS)
        severity = _SEVERITY_ALIASES.get(str(severity_value).upper(), LogSeverity.UNKNOWN) if severity_value else LogSeverity.UNKNOWN

        service = self._first_present(record, _SERVICE_KEYS) or default_service
        message = self._first_present(record, _MESSAGE_KEYS) or json.dumps(record)
        stacktrace = self._first_present(record, _STACKTRACE_KEYS)

        return LogEntry(
            timestamp=timestamp,
            raw_timestamp=raw_timestamp,
            severity=severity,
            service=str(service),
            message=str(message),
            stacktrace=str(stacktrace) if stacktrace else None,
            source_file=filename,
            line_number=line_number,
        )

    @staticmethod
    def _first_present(record: dict, keys: tuple[str, ...]) -> str | None:
        for key in keys:
            if key in record and record[key] not in (None, ""):
                return record[key]
        return None

    @staticmethod
    def _resolve_timestamp(raw_value) -> tuple:
        if raw_value is None:
            return None, None
        text = str(raw_value)
        timestamp, matched_raw = extract_timestamp(text)
        return timestamp, matched_raw or text
