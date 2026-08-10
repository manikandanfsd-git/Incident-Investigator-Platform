"""Domain model for a critical event detected during log normalization."""

from datetime import datetime

from pydantic import BaseModel

from app.core.constants import CriticalEventType, LogSeverity


class CriticalEvent(BaseModel):
    """A log entry flagged as significant to the incident investigation."""

    event_type: CriticalEventType
    timestamp: datetime | None
    raw_timestamp: str | None
    severity: LogSeverity
    service: str
    message: str
    stacktrace: str | None
    source_file: str
    line_number: int
