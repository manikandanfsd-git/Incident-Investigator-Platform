"""The fully-assembled context handed to the PromptBuilder."""

from datetime import datetime

from pydantic import BaseModel

from app.models.critical_event import CriticalEvent
from app.models.log_entry import LogEntry


class IncidentMetadata(BaseModel):
    title: str
    description: str | None = None


class InvestigationContext(BaseModel):
    """Everything Claude needs to investigate the incident, and nothing it must guess."""

    incident: IncidentMetadata
    source_files: list[str]
    total_log_entries: int
    time_range_start: datetime | None
    time_range_end: datetime | None
    services_seen: list[str]
    severity_counts: dict[str, int]
    timeline: list[LogEntry]
    critical_events: list[CriticalEvent]
