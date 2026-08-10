from app.core.constants import CriticalEventType, LogSeverity
from app.models.log_entry import LogEntry
from app.services.critical_event_extractor import CriticalEventExtractor


def make_entry(message: str, severity: LogSeverity = LogSeverity.INFO, **overrides) -> LogEntry:
    defaults = dict(
        timestamp=None,
        raw_timestamp=None,
        severity=severity,
        service="checkout",
        message=message,
        stacktrace=None,
        source_file="app.log",
        line_number=1,
    )
    defaults.update(overrides)
    return LogEntry(**defaults)


def test_matches_connection_refused_pattern():
    entries = [make_entry("could not connect to db-primary:5432: connection refused", LogSeverity.ERROR)]
    events = CriticalEventExtractor().extract(entries)

    assert len(events) == 1
    assert events[0].event_type == CriticalEventType.CONNECTION_REFUSED


def test_error_severity_with_no_pattern_match_still_flagged_via_fallback():
    entries = [make_entry("something went wrong in a way we don't recognize", LogSeverity.ERROR)]
    events = CriticalEventExtractor().extract(entries)

    assert len(events) == 1
    assert events[0].event_type == CriticalEventType.EXCEPTION


def test_info_severity_with_no_pattern_match_is_not_flagged():
    entries = [make_entry("checkout completed successfully", LogSeverity.INFO)]
    events = CriticalEventExtractor().extract(entries)

    assert events == []


def test_single_entry_matching_multiple_categories_produces_multiple_events():
    entries = [make_entry("configuration reloaded after a connection refused error", LogSeverity.ERROR)]
    events = CriticalEventExtractor().extract(entries)

    event_types = {e.event_type for e in events}
    assert CriticalEventType.CONNECTION_REFUSED in event_types
    assert CriticalEventType.CONFIGURATION_CHANGE in event_types


def test_http_500_pattern_detected():
    entries = [make_entry("request failed with status=500", LogSeverity.ERROR)]
    events = CriticalEventExtractor().extract(entries)
    assert any(e.event_type == CriticalEventType.HTTP_500 for e in events)


def test_stacktrace_content_is_also_scanned_for_patterns():
    entries = [
        make_entry(
            "Unhandled exception",
            LogSeverity.FATAL,
            stacktrace="ConnectionRefusedError: [Errno 111] Connection refused",
        )
    ]
    events = CriticalEventExtractor().extract(entries)
    event_types = {e.event_type for e in events}
    assert CriticalEventType.CONNECTION_REFUSED in event_types
