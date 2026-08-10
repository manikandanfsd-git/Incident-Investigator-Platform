"""Top-level orchestrator for the full investigation flow:

parse files -> build timeline -> extract critical events -> build context
-> build prompt -> call AI provider -> validate JSON -> assemble response.

This is the only class that knows the full pipeline; every stage it calls
is injected as an interface/collaborator so each stage stays independently
testable and swappable.
"""

import logging
import time
import uuid
from datetime import datetime, timezone

from app.clients.ai_provider import AIProvider
from app.core.config import Settings
from app.models.investigation_context import IncidentMetadata
from app.prompts.prompt_builder import PromptBuilder
from app.schemas.api_models import IncidentInfo, InvestigateResponse
from app.services.critical_event_extractor import CriticalEventExtractor
from app.services.investigation_context_builder import InvestigationContextBuilder
from app.services.investigation_metrics_builder import InvestigationMetricsBuilder
from app.services.investigation_response_parser import InvestigationResponseParser
from app.services.log_parsing_service import LogParsingService, UploadedFile
from app.services.timeline_service import TimelineService

logger = logging.getLogger(__name__)


class InvestigationService:
    def __init__(
        self,
        log_parsing_service: LogParsingService,
        timeline_service: TimelineService,
        critical_event_extractor: CriticalEventExtractor,
        context_builder: InvestigationContextBuilder,
        prompt_builder: PromptBuilder,
        ai_provider: AIProvider,
        response_parser: InvestigationResponseParser,
        metrics_builder: InvestigationMetricsBuilder,
        settings: Settings,
    ):
        self._log_parsing_service = log_parsing_service
        self._timeline_service = timeline_service
        self._critical_event_extractor = critical_event_extractor
        self._context_builder = context_builder
        self._prompt_builder = prompt_builder
        self._ai_provider = ai_provider
        self._response_parser = response_parser
        self._metrics_builder = metrics_builder
        self._settings = settings

    async def investigate(self, incident: IncidentMetadata, files: list[UploadedFile]) -> InvestigateResponse:
        started_at = time.monotonic()

        entries = self._log_parsing_service.parse_files(files)
        timeline = self._timeline_service.build_timeline(entries)
        critical_events = self._critical_event_extractor.extract(timeline)
        context = self._context_builder.build(
            incident=incident,
            source_files=[file.filename for file in files],
            timeline=timeline,
            critical_events=critical_events,
        )

        logger.info(
            "Built investigation context for '%s': %d log entries, %d critical events, services=%s",
            incident.title,
            context.total_log_entries,
            len(context.critical_events),
            context.services_seen,
        )

        prompt = self._prompt_builder.build(context)
        ai_started_at = time.monotonic()
        ai_response = await self._ai_provider.generate_investigation(prompt)
        ai_processing_seconds = time.monotonic() - ai_started_at
        report = self._response_parser.parse(ai_response.content)

        # Metrics are built from the pre-cap lists, not context.timeline /
        # context.critical_events — those are truncated for prompt size and would
        # under-report on any incident larger than the cap.
        metrics = self._metrics_builder.build(
            entries=timeline,
            critical_events=critical_events,
            ai_processing_seconds=ai_processing_seconds,
            investigation_duration_seconds=time.monotonic() - started_at,
        )

        return InvestigateResponse(
            incident=IncidentInfo(
                title=context.incident.title,
                description=context.incident.description,
                source_files=context.source_files,
                total_log_entries=context.total_log_entries,
                time_range_start=context.time_range_start,
                time_range_end=context.time_range_end,
                services_seen=context.services_seen,
            ),
            report=report,
            generated_at=datetime.now(timezone.utc),
            model_used=self._settings.openrouter_model,
            investigation_id=str(uuid.uuid4()),
            metrics=metrics,
            ai_usage={
                "prompt_tokens": ai_response.prompt_tokens,
                "completion_tokens": ai_response.completion_tokens,
                "total_tokens": ai_response.total_tokens,
                "cached_tokens": ai_response.cached_tokens,
                "cost": ai_response.cost,
            },
        )
