import logging

from app.core.constants import LogSeverity
from app.models.investigation_context import IncidentMetadata
from app.models.log_entry import LogEntry
from app.services.investigation_context_builder import InvestigationContextBuilder


def make_entries(n: int) -> list[LogEntry]:
    return [
        LogEntry(
            timestamp=None,
            raw_timestamp=None,
            severity=LogSeverity.INFO,
            service="svc",
            message=f"entry {i}",
            stacktrace=None,
            source_file="app.log",
            line_number=i,
        )
        for i in range(n)
    ]


def test_no_truncation_when_under_limit():
    builder = InvestigationContextBuilder()
    result = builder._cap(make_entries(5), limit=10, label="timeline")
    assert len(result) == 5


def test_truncation_keeps_both_the_start_and_the_end():
    builder = InvestigationContextBuilder()
    entries = make_entries(100)
    result = builder._cap(entries, limit=10, label="timeline")

    assert len(result) == 10
    messages = [e.message for e in result]
    assert messages[0] == "entry 0"
    assert messages[-1] == "entry 99"
    # confirms it's genuinely head+tail, not just head
    assert any(m == "entry 95" for m in messages)


def test_truncation_logs_a_warning(caplog):
    builder = InvestigationContextBuilder()
    with caplog.at_level(logging.WARNING):
        builder._cap(make_entries(50), limit=10, label="timeline")

    assert any("Capping timeline" in record.message for record in caplog.records)


def test_build_produces_correct_aggregates_end_to_end():
    builder = InvestigationContextBuilder()
    entries = make_entries(3)
    context = builder.build(
        incident=IncidentMetadata(title="Test incident", description=None),
        source_files=["app.log"],
        timeline=entries,
        critical_events=[],
    )

    assert context.total_log_entries == 3
    assert context.services_seen == ["svc"]
    assert context.severity_counts == {"INFO": 3}
    assert context.time_range_start is None  # no entries had timestamps
