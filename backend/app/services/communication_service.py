"""Generates stakeholder communications from a completed investigation.

The counterpart to InvestigationService: that one investigates, this one
communicates. It never re-investigates and never touches logs — it consumes an
already-validated InvestigationReport and produces audience-specific drafts.

All five communications come from a single AI call. Regenerating one audience is
a separate, explicitly user-triggered call, not an automatic fan-out.
"""

import logging

from app.clients.ai_provider import AIProvider
from app.core.constants import CommunicationAudience
from app.prompts.communication_prompt_builder import CommunicationPromptBuilder
from app.schemas.api_models import IncidentInfo
from app.schemas.communication import CommunicationBundle, CommunicationDraft
from app.schemas.investigation_report import InvestigationReport
from app.services.communication_response_parser import CommunicationResponseParser

logger = logging.getLogger(__name__)


class CommunicationService:
    def __init__(
        self,
        prompt_builder: CommunicationPromptBuilder,
        ai_provider: AIProvider,
        response_parser: CommunicationResponseParser,
    ):
        self._prompt_builder = prompt_builder
        self._ai_provider = ai_provider
        self._response_parser = response_parser

    async def generate_all(
        self, incident: IncidentInfo, report: InvestigationReport
    ) -> CommunicationBundle:
        logger.info(
            "Generating all stakeholder communications for '%s' (severity=%s, %d evidence items)",
            incident.title,
            report.severity.value,
            len(report.evidence),
        )

        prompt = self._prompt_builder.build_all(incident, report)
        ai_response = await self._ai_provider.generate_communications(prompt)
        return self._response_parser.parse_bundle(ai_response.content)

    async def regenerate(
        self,
        incident: IncidentInfo,
        report: InvestigationReport,
        audience: CommunicationAudience,
    ) -> CommunicationDraft:
        logger.info(
            "Regenerating the %s communication for '%s'", audience.value, incident.title
        )

        prompt = self._prompt_builder.build_single(incident, report, audience)
        ai_response = await self._ai_provider.generate_communications(prompt)
        return self._response_parser.parse_single(ai_response.content, audience)
