"""Formats the incident metadata and aggregate stats into a readable text block."""

import json

from app.models.investigation_context import InvestigationContext


class ContextFormatter:
    def format(self, context: InvestigationContext) -> str:
        incident = context.incident
        time_range = self._format_time_range(context)

        lines = [
            f"Incident Title: {incident.title}",
            f"Incident Description: {incident.description or 'Not provided'}",
            f"Source Files: {', '.join(context.source_files)}",
            f"Total Log Entries Parsed: {context.total_log_entries}",
            f"Time Range: {time_range}",
            f"Services Observed: {', '.join(context.services_seen) or 'none detected'}",
            f"Severity Counts: {json.dumps(context.severity_counts)}",
        ]
        return "\n".join(lines)

    @staticmethod
    def _format_time_range(context: InvestigationContext) -> str:
        if context.time_range_start is None or context.time_range_end is None:
            return "unknown (no timestamps could be parsed from the uploaded logs)"
        return f"{context.time_range_start.isoformat()} to {context.time_range_end.isoformat()}"
