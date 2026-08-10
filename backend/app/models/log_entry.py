"""Domain model for a single normalized log line."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.core.constants import LogSeverity


class LogEntry(BaseModel):
    """A single, normalized log line extracted from an uploaded file."""

    timestamp: datetime | None = Field(
        default=None, description="Parsed timestamp, if one could be extracted."
    )
    raw_timestamp: str | None = Field(
        default=None, description="Original timestamp text as it appeared in the source file."
    )
    severity: LogSeverity = Field(default=LogSeverity.UNKNOWN)
    service: str = Field(description="Source service/component, derived from filename or content.")
    message: str = Field(description="The log message body.")
    stacktrace: str | None = Field(default=None, description="Associated stacktrace, if present.")
    source_file: str = Field(description="Name of the uploaded file this entry came from.")
    line_number: int = Field(description="1-indexed line number within the source file.")

    def sort_key(self) -> tuple[int, datetime | str]:
        """Entries with a real timestamp sort before undated ones (kept in file order)."""
        if self.timestamp is not None:
            return (0, self.timestamp)
        return (1, f"{self.source_file}:{self.line_number:010d}")
