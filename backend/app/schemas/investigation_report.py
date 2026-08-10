"""The strict JSON contract Claude must return, and that the API returns to the frontend.

Field names are camelCase on the wire (matching the frontend TypeScript types)
via alias generation, while the Python side stays snake_case.
"""

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

from app.core.constants import IncidentSeverity


class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        protected_namespaces=(),
    )


class TimelineEntry(CamelModel):
    timestamp: str = Field(description="ISO-8601 timestamp or original raw timestamp text.")
    event: str = Field(description="What happened at this point in time.")
    service: str | None = Field(default=None)
    severity: str | None = Field(default=None)


class RootCause(CamelModel):
    summary: str = Field(description="One or two sentence root cause statement.")
    explanation: str = Field(description="Detailed causal explanation grounded in evidence.")
    contributing_factors: list[str] = Field(default_factory=list)


class EvidenceItem(CamelModel):
    description: str = Field(description="Why this log line matters to the investigation.")
    source: str = Field(description="Source file name the evidence was taken from.")
    timestamp: str | None = Field(default=None)
    snippet: str = Field(description="The exact log line(s) supporting the claim.")


class InvestigationReport(CamelModel):
    summary: str = Field(description="Executive summary of the incident.")
    severity: IncidentSeverity
    confidence: float = Field(ge=0.0, le=1.0, description="Model's confidence in this investigation.")
    timeline: list[TimelineEntry] = Field(default_factory=list)
    root_cause: RootCause
    evidence: list[EvidenceItem] = Field(default_factory=list)
    affected_services: list[str] = Field(default_factory=list)
    business_impact: str
    immediate_actions: list[str] = Field(default_factory=list)
    long_term_recommendations: list[str] = Field(default_factory=list)
    preventive_measures: list[str] = Field(default_factory=list)
    postmortem: str = Field(description="Full AI-generated postmortem narrative.")
