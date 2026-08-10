"""Generic parser for .log and .txt files.

Handles common production log shapes: application logs with severity
labels (INFO/WARN/ERROR/FATAL), syslog-style lines, nginx access/error
logs, and multi-line stacktraces attached to the preceding entry.
"""

import re

from app.core.constants import LogSeverity
from app.models.log_entry import LogEntry
from app.parsers.base import LogParser
from app.utils.file_validation import derive_service_name
from app.utils.timestamp_utils import extract_timestamp

_SEVERITY_PATTERN = re.compile(
    r"\b(TRACE|DEBUG|INFO|WARN(?:ING)?|ERROR|FATAL|CRITICAL)\b", re.IGNORECASE
)

_SEVERITY_MAP = {
    "TRACE": LogSeverity.TRACE,
    "DEBUG": LogSeverity.DEBUG,
    "INFO": LogSeverity.INFO,
    "WARN": LogSeverity.WARN,
    "WARNING": LogSeverity.WARN,
    "ERROR": LogSeverity.ERROR,
    "FATAL": LogSeverity.FATAL,
    "CRITICAL": LogSeverity.FATAL,
}

# nginx combined log format: IP - - [timestamp] "METHOD path HTTP/x" status size ...
_NGINX_ACCESS_PATTERN = re.compile(
    r'^\S+ \S+ \S+ \[[^\]]+\] "(?P<request>[^"]*)" (?P<status>\d{3}) (?P<size>\d+|-)'
)

# A continuation line (stacktrace frame) rather than a new log entry.
_CONTINUATION_PATTERN = re.compile(
    r"^\s+|^(at |Caused by:|\.\.\. \d+ more|File \"|Traceback)"
)


class TextLogParser(LogParser):
    def parse(self, filename: str, content: str) -> list[LogEntry]:
        default_service = derive_service_name(filename)
        entries: list[LogEntry] = []
        current: LogEntry | None = None
        # Accumulated as a list and joined once per entry (not on every
        # continuation line) to avoid O(n^2) string copying on files with
        # very long stacktraces/continuation blocks.
        stacktrace_lines: list[str] = []

        for line_number, raw_line in enumerate(content.splitlines(), start=1):
            line = raw_line.rstrip()
            if not line.strip():
                continue

            if current is not None and _CONTINUATION_PATTERN.match(raw_line):
                stacktrace_lines.append(line)
                continue

            if current is not None and stacktrace_lines:
                current.stacktrace = "\n".join(stacktrace_lines)
                stacktrace_lines = []

            timestamp, raw_timestamp = extract_timestamp(line)
            severity, service, message = self._parse_line_body(line, default_service)

            current = LogEntry(
                timestamp=timestamp,
                raw_timestamp=raw_timestamp,
                severity=severity,
                service=service,
                message=message,
                stacktrace=None,
                source_file=filename,
                line_number=line_number,
            )
            entries.append(current)

        if current is not None and stacktrace_lines:
            current.stacktrace = "\n".join(stacktrace_lines)

        return entries

    def _parse_line_body(self, line: str, default_service: str) -> tuple[LogSeverity, str, str]:
        nginx_match = _NGINX_ACCESS_PATTERN.search(line)
        if nginx_match:
            status = int(nginx_match.group("status"))
            severity = self._severity_from_http_status(status)
            return severity, default_service, line

        severity_match = _SEVERITY_PATTERN.search(line)
        severity = _SEVERITY_MAP.get(severity_match.group(1).upper(), LogSeverity.UNKNOWN) if severity_match else LogSeverity.UNKNOWN

        service = self._extract_bracketed_service(line) or default_service
        return severity, service, line

    @staticmethod
    def _severity_from_http_status(status: int) -> LogSeverity:
        if status >= 500:
            return LogSeverity.ERROR
        if status >= 400:
            return LogSeverity.WARN
        return LogSeverity.INFO

    @staticmethod
    def _extract_bracketed_service(line: str) -> str | None:
        # Matches patterns like: ... [order-service] ... or ... [svc:payments] ...
        for match in re.finditer(r"\[([a-zA-Z][\w.\-]*)\]", line):
            token = match.group(1)
            if token.upper() not in _SEVERITY_MAP and not token[0].isdigit():
                return token.lower()
        return None
