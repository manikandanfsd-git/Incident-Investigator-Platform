"""Assembles the final InvestigationContext handed to the PromptBuilder."""

import logging
from collections import Counter

from app.core.constants import MAX_CRITICAL_EVENTS_IN_PROMPT, MAX_LOG_ENTRIES_IN_PROMPT
from app.models.critical_event import CriticalEvent
from app.models.investigation_context import IncidentMetadata, InvestigationContext
from app.models.log_entry import LogEntry

logger = logging.getLogger(__name__)


class InvestigationContextBuilder:
    def build(
        self,
        incident: IncidentMetadata,
        source_files: list[str],
        timeline: list[LogEntry],
        critical_events: list[CriticalEvent],
    ) -> InvestigationContext:
        dated_entries = [entry for entry in timeline if entry.timestamp is not None]

        return InvestigationContext(
            incident=incident,
            source_files=source_files,
            total_log_entries=len(timeline),
            time_range_start=dated_entries[0].timestamp if dated_entries else None,
            time_range_end=dated_entries[-1].timestamp if dated_entries else None,
            services_seen=sorted({entry.service for entry in timeline}),
            severity_counts=dict(Counter(entry.severity.value for entry in timeline)),
            timeline=self._cap(timeline, MAX_LOG_ENTRIES_IN_PROMPT, "timeline"),
            critical_events=self._cap(critical_events, MAX_CRITICAL_EVENTS_IN_PROMPT, "critical events"),
        )

    @staticmethod
    def _cap(items: list, limit: int, label: str) -> list:
        """Prevent runaway prompt size while keeping both ends of the incident:
        the trigger is usually at the start and detection/resolution at the
        end, so naive head-only truncation silently drops how it was resolved.
        Split the budget evenly between head and tail instead.
        """
        if len(items) <= limit:
            return items

        logger.warning(
            "Capping %s from %d to %d entries for the prompt (keeping both the start and end)",
            label, len(items), limit,
        )
        head_size = limit // 2
        tail_size = limit - head_size
        return items[:head_size] + items[-tail_size:]
