"""Aggregates deterministic metrics about an investigation run.

Pure counting over data the investigation pipeline already produced — no AI, no
re-parsing, no second pass over the logs. This is instrumentation of the existing
flow, not a change to it.

IMPORTANT: this must be fed the UNCAPPED entry and critical-event lists. The lists
inside InvestigationContext are deliberately truncated by InvestigationContextBuilder
to bound prompt size, so counting those would silently under-report on any incident
larger than the cap.
"""

from collections import Counter

from app.core.constants import CriticalEventType, LogSeverity
from app.models.critical_event import CriticalEvent
from app.models.log_entry import LogEntry
from app.schemas.api_models import InvestigationMetrics

# ERROR and FATAL both represent a hard failure to an operator reading the dashboard.
_ERROR_SEVERITIES = {LogSeverity.ERROR, LogSeverity.FATAL}


class InvestigationMetricsBuilder:
    def build(
        self,
        entries: list[LogEntry],
        critical_events: list[CriticalEvent],
        ai_processing_seconds: float,
        investigation_duration_seconds: float,
    ) -> InvestigationMetrics:
        severity_counts = Counter(entry.severity.value for entry in entries)
        event_type_counts = Counter(event.event_type.value for event in critical_events)

        return InvestigationMetrics(
            files_uploaded=len({entry.source_file for entry in entries}),
            log_entries=len(entries),
            total_critical_events=len(critical_events),
            error_count=sum(severity_counts[severity.value] for severity in _ERROR_SEVERITIES),
            warning_count=severity_counts[LogSeverity.WARN.value],
            exception_count=event_type_counts[CriticalEventType.EXCEPTION.value],
            severity_counts=dict(severity_counts),
            critical_event_type_counts=dict(event_type_counts),
            ai_processing_seconds=round(ai_processing_seconds, 2),
            investigation_duration_seconds=round(investigation_duration_seconds, 2),
        )
