"""Request/response envelopes for the public API surface."""

from datetime import datetime

from pydantic import Field

from app.core.constants import CommunicationAudience
from app.schemas.investigation_report import CamelModel, InvestigationReport


class IncidentInfo(CamelModel):
    title: str
    description: str | None = None
    source_files: list[str]
    total_log_entries: int
    time_range_start: datetime | None
    time_range_end: datetime | None
    services_seen: list[str]


class InvestigationMetrics(CamelModel):
    """Deterministic counts and timings from the investigation run.

    Surfaced so the dashboard can report what the pipeline actually saw. Every
    field is computed from data the pipeline already produced — nothing here
    influences or is derived from the AI's reasoning.
    """

    files_uploaded: int
    log_entries: int
    total_critical_events: int
    error_count: int = Field(description="Log entries at ERROR or FATAL severity.")
    warning_count: int
    exception_count: int = Field(description="Critical events classified as exceptions.")
    severity_counts: dict[str, int] = Field(description="Log entry count per severity level.")
    critical_event_type_counts: dict[str, int] = Field(
        description="Critical event count per detected event type."
    )
    ai_processing_seconds: float = Field(description="Wall-clock time spent awaiting the AI provider.")
    investigation_duration_seconds: float = Field(
        description="Wall-clock time for the full investigation, parsing through validation."
    )


class AIUsage(CamelModel):
    """Usage and billing reported by the upstream model provider."""

    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None
    cached_tokens: int | None = None
    cost: float | None = Field(default=None, description="Cost in OpenRouter credits/USD.")


class InvestigateResponse(CamelModel):
    incident: IncidentInfo
    report: InvestigationReport
    generated_at: datetime
    model_used: str
    investigation_id: str
    metrics: InvestigationMetrics
    ai_usage: AIUsage | None = None


class CommunicationGenerationRequest(CamelModel):
    """Replays a completed investigation back to the server to draft communications from.

    Deliberately narrower than InvestigateResponse: drafting needs the findings, not
    the envelope metadata (generatedAt/modelUsed/metrics), so those are not accepted
    here. There is no database — the client holds the investigation and sends the
    parts that matter.
    """

    incident: IncidentInfo
    report: InvestigationReport


class CommunicationRegenerationRequest(CommunicationGenerationRequest):
    audience: CommunicationAudience


class ErrorResponse(CamelModel):
    error: str
    detail: str
    request_id: str | None = Field(default=None)
