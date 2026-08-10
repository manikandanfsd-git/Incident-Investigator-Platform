"""Formats a completed investigation into the text block the communication prompt reads from.

This is the "reuse the investigation JSON" step: nothing here re-derives, re-analyses,
or recomputes anything. It only reshapes an already-validated InvestigationReport into
readable prose for the prompt.

The timeline and evidence lists are capped, unlike in the investigation prompt: drafting
a message needs the shape of the incident, not every log line that proved it. This keeps
the communication call substantially cheaper than the investigation call it follows.
"""

from app.core.constants import (
    MAX_EVIDENCE_ITEMS_IN_COMMUNICATION_PROMPT,
    MAX_TIMELINE_ENTRIES_IN_COMMUNICATION_PROMPT,
)
from app.schemas.api_models import IncidentInfo
from app.schemas.investigation_report import InvestigationReport


class CommunicationContextFormatter:
    def format(self, incident: IncidentInfo, report: InvestigationReport) -> str:
        sections = [
            self._format_incident(incident),
            self._format_findings(report),
            self._format_timeline(report),
            self._format_evidence(report),
            self._format_actions(report),
            f"## Full Postmortem\n{report.postmortem}",
        ]
        return "\n\n".join(sections)

    @staticmethod
    def _format_incident(incident: IncidentInfo) -> str:
        lines = [
            "## Incident",
            f"Title: {incident.title}",
            f"Description: {incident.description or 'Not provided'}",
            f"Duration: {_format_duration(incident)}",
            f"Services Observed: {', '.join(incident.services_seen) or 'none detected'}",
            f"Log Entries Analyzed: {incident.total_log_entries}",
            f"Source Files: {', '.join(incident.source_files)}",
        ]
        return "\n".join(lines)

    @staticmethod
    def _format_findings(report: InvestigationReport) -> str:
        lines = [
            "## Investigation Findings",
            f"Severity: {report.severity.value}",
            f"Investigator Confidence: {report.confidence:.0%}",
            f"Affected Services: {', '.join(report.affected_services) or 'none identified'}",
            "",
            f"Executive Summary: {report.summary}",
            "",
            f"Root Cause: {report.root_cause.summary}",
            f"Root Cause Detail: {report.root_cause.explanation}",
        ]

        if report.root_cause.contributing_factors:
            lines.append("Contributing Factors:")
            lines.extend(f"  - {factor}" for factor in report.root_cause.contributing_factors)

        lines.extend(["", f"Business Impact: {report.business_impact}"])
        return "\n".join(lines)

    @staticmethod
    def _format_timeline(report: InvestigationReport) -> str:
        if not report.timeline:
            return "## Incident Timeline\nNo timeline entries were established."

        entries = _cap(report.timeline, MAX_TIMELINE_ENTRIES_IN_COMMUNICATION_PROMPT)
        lines = ["## Incident Timeline"]
        lines.extend(
            f"- {entry.timestamp}"
            f"{f' [{entry.service}]' if entry.service else ''}"
            f"{f' ({entry.severity})' if entry.severity else ''}"
            f" — {entry.event}"
            for entry in entries
        )
        return "\n".join(lines)

    @staticmethod
    def _format_evidence(report: InvestigationReport) -> str:
        if not report.evidence:
            return "## Supporting Evidence\nNo supporting evidence was recorded."

        items = _cap(report.evidence, MAX_EVIDENCE_ITEMS_IN_COMMUNICATION_PROMPT)
        lines = ["## Supporting Evidence"]
        for index, item in enumerate(items, start=1):
            lines.append(f"[{index}] {item.description} (source: {item.source})")
            lines.append(f"    {item.snippet}")
        return "\n".join(lines)

    @staticmethod
    def _format_actions(report: InvestigationReport) -> str:
        lines = ["## Remediation"]
        for heading, items in (
            ("Immediate Actions", report.immediate_actions),
            ("Long-Term Recommendations", report.long_term_recommendations),
            ("Preventive Measures", report.preventive_measures),
        ):
            lines.append(f"{heading}:")
            if items:
                lines.extend(f"  - {item}" for item in items)
            else:
                lines.append("  - None identified.")
        return "\n".join(lines)


def _format_duration(incident: IncidentInfo) -> str:
    if incident.time_range_start is None or incident.time_range_end is None:
        return "unknown (no timestamps could be parsed from the uploaded logs)"

    total_seconds = int((incident.time_range_end - incident.time_range_start).total_seconds())
    minutes, seconds = divmod(max(total_seconds, 0), 60)
    readable = f"{minutes}m {seconds}s" if minutes else f"{seconds}s"
    return (
        f"{incident.time_range_start.isoformat()} to {incident.time_range_end.isoformat()} "
        f"({readable} of log coverage)"
    )


def _cap(items: list, limit: int) -> list:
    """Keep both ends of the incident when trimming.

    Same reasoning as InvestigationContextBuilder._cap: the trigger is at the start
    and the resolution at the end, so head-only truncation would silently drop how
    the incident was actually fixed — exactly the part most communications lead with.
    """
    if len(items) <= limit:
        return items
    head_size = limit // 2
    tail_size = limit - head_size
    return items[:head_size] + items[-tail_size:]
