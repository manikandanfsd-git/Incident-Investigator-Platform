from datetime import datetime, timezone

from app.core.constants import CriticalEventType, LogSeverity
from app.models.critical_event import CriticalEvent
from app.models.log_entry import LogEntry
from app.services.investigation_metrics_builder import InvestigationMetricsBuilder


def make_entry(severity: LogSeverity, source_file: str = "application.log", line: int = 1) -> LogEntry:
    return LogEntry(
        timestamp=datetime(2026, 8, 5, 14, 12, tzinfo=timezone.utc),
        raw_timestamp="2026-08-05T14:12:00Z",
        severity=severity,
        service="checkout-service",
        message="Something happened.",
        stacktrace=None,
        source_file=source_file,
        line_number=line,
    )


def make_event(event_type: CriticalEventType, severity: LogSeverity = LogSeverity.ERROR) -> CriticalEvent:
    return CriticalEvent(
        event_type=event_type,
        timestamp=datetime(2026, 8, 5, 14, 12, tzinfo=timezone.utc),
        raw_timestamp="2026-08-05T14:12:00Z",
        severity=severity,
        service="checkout-service",
        message="Something failed.",
        stacktrace=None,
        source_file="application.log",
        line_number=1,
    )


def test_counts_entries_files_and_events():
    entries = [
        make_entry(LogSeverity.INFO, "application.log"),
        make_entry(LogSeverity.WARN, "application.log"),
        make_entry(LogSeverity.ERROR, "database.log"),
    ]
    events = [make_event(CriticalEventType.EXCEPTION), make_event(CriticalEventType.TIMEOUT)]

    metrics = InvestigationMetricsBuilder().build(entries, events, 12.0, 15.0)

    assert metrics.log_entries == 3
    assert metrics.files_uploaded == 2
    assert metrics.total_critical_events == 2


def test_error_count_includes_both_error_and_fatal():
    entries = [
        make_entry(LogSeverity.ERROR),
        make_entry(LogSeverity.FATAL),
        make_entry(LogSeverity.WARN),
        make_entry(LogSeverity.INFO),
    ]

    metrics = InvestigationMetricsBuilder().build(entries, [], 1.0, 2.0)

    assert metrics.error_count == 2
    assert metrics.warning_count == 1


def test_exception_count_only_counts_exception_type_events():
    events = [
        make_event(CriticalEventType.EXCEPTION),
        make_event(CriticalEventType.EXCEPTION),
        make_event(CriticalEventType.DATABASE_ERROR),
    ]

    metrics = InvestigationMetricsBuilder().build([], events, 1.0, 2.0)

    assert metrics.exception_count == 2
    assert metrics.critical_event_type_counts["DATABASE_ERROR"] == 1


def test_severity_counts_are_reported_per_level():
    entries = [
        make_entry(LogSeverity.INFO),
        make_entry(LogSeverity.INFO),
        make_entry(LogSeverity.ERROR),
    ]

    metrics = InvestigationMetricsBuilder().build(entries, [], 1.0, 2.0)

    assert metrics.severity_counts == {"INFO": 2, "ERROR": 1}


def test_absent_severities_and_event_types_report_zero_not_an_error():
    metrics = InvestigationMetricsBuilder().build([make_entry(LogSeverity.INFO)], [], 1.0, 2.0)

    assert metrics.error_count == 0
    assert metrics.warning_count == 0
    assert metrics.exception_count == 0


def test_timings_are_rounded_for_display():
    metrics = InvestigationMetricsBuilder().build([], [], 12.3456, 15.6789)

    assert metrics.ai_processing_seconds == 12.35
    assert metrics.investigation_duration_seconds == 15.68


def test_counts_the_full_uncapped_population():
    """Regression guard: metrics must be built from the pre-truncation lists.

    InvestigationContextBuilder caps the prompt's copies at 400 entries / 150 events.
    If metrics were ever computed from those capped lists instead, these totals would
    silently clamp and the dashboard would under-report large incidents.
    """
    entries = [make_entry(LogSeverity.ERROR, line=index) for index in range(500)]
    events = [make_event(CriticalEventType.EXCEPTION) for _ in range(200)]

    metrics = InvestigationMetricsBuilder().build(entries, events, 1.0, 2.0)

    assert metrics.log_entries == 500
    assert metrics.error_count == 500
    assert metrics.total_critical_events == 200
    assert metrics.exception_count == 200
