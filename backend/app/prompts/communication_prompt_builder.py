"""Assembles the prompts sent to the AI provider for stakeholder communications.

Mirrors prompt_builder.py: this is the only thing that knows how the comms persona,
the audience templates, the finished investigation, and the JSON schema are combined.
CommunicationService and the AI client never see the pieces — only the finished
PromptPayload — so prompt structure can change without touching either layer.

build_all and build_single share every component. The only differences are which
audience instructions are included and which schema is demanded, both of which are
looked up rather than restated.
"""

from abc import ABC, abstractmethod

from app.core.constants import CommunicationAudience
from app.models.prompt_payload import PromptPayload
from app.prompts.communication_context_formatter import CommunicationContextFormatter
from app.prompts.communication_instructions import (
    BUNDLE_TASK_INSTRUCTIONS,
    COMMUNICATION_OUTPUT_FORMAT_INSTRUCTIONS,
    NO_REINVESTIGATION_NOTICE,
    UNTRUSTED_INVESTIGATION_DATA_NOTICE,
    build_single_audience_task_instructions,
)
from app.prompts.communication_json_schema_provider import CommunicationJsonSchemaProvider
from app.prompts.communication_system_prompt_provider import CommunicationSystemPromptProvider
from app.prompts.communication_templates import AUDIENCE_INSTRUCTIONS, AUDIENCE_LABELS
from app.schemas.api_models import IncidentInfo
from app.schemas.investigation_report import InvestigationReport


class CommunicationPromptBuilder(ABC):
    @abstractmethod
    def build_all(self, incident: IncidentInfo, report: InvestigationReport) -> PromptPayload:
        """Prompt for generating all five communications in a single call."""
        raise NotImplementedError

    @abstractmethod
    def build_single(
        self, incident: IncidentInfo, report: InvestigationReport, audience: CommunicationAudience
    ) -> PromptPayload:
        """Prompt for regenerating one audience's communication on its own."""
        raise NotImplementedError


class ClaudeCommunicationPromptBuilder(CommunicationPromptBuilder):
    def __init__(
        self,
        system_prompt_provider: CommunicationSystemPromptProvider,
        json_schema_provider: CommunicationJsonSchemaProvider,
        context_formatter: CommunicationContextFormatter,
    ):
        self._system_prompt_provider = system_prompt_provider
        self._json_schema_provider = json_schema_provider
        self._context_formatter = context_formatter

    def build_all(self, incident: IncidentInfo, report: InvestigationReport) -> PromptPayload:
        audience_block = "\n\n".join(
            build_instructions() for build_instructions in AUDIENCE_INSTRUCTIONS.values()
        )
        return PromptPayload(
            system_prompt=self._build_system_prompt(
                audience_block=audience_block,
                schema_text=self._json_schema_provider.build_bundle_schema_text(),
            ),
            user_prompt=self._build_user_prompt(incident, report, BUNDLE_TASK_INSTRUCTIONS),
        )

    def build_single(
        self, incident: IncidentInfo, report: InvestigationReport, audience: CommunicationAudience
    ) -> PromptPayload:
        return PromptPayload(
            system_prompt=self._build_system_prompt(
                audience_block=AUDIENCE_INSTRUCTIONS[audience](),
                schema_text=self._json_schema_provider.build_single_schema_text(audience),
            ),
            user_prompt=self._build_user_prompt(
                incident,
                report,
                build_single_audience_task_instructions(AUDIENCE_LABELS[audience]),
            ),
        )

    def _build_system_prompt(self, audience_block: str, schema_text: str) -> str:
        return (
            f"{self._system_prompt_provider.build()}\n\n"
            f"{NO_REINVESTIGATION_NOTICE}\n\n"
            "## Audience Rules\n"
            f"{audience_block}\n\n"
            f"{COMMUNICATION_OUTPUT_FORMAT_INSTRUCTIONS}\n\n"
            f"JSON Schema you must conform to exactly:\n{schema_text}"
        )

    def _build_user_prompt(
        self, incident: IncidentInfo, report: InvestigationReport, task_instructions: str
    ) -> str:
        investigation_block = self._context_formatter.format(incident, report)
        return (
            f"{UNTRUSTED_INVESTIGATION_DATA_NOTICE}\n\n"
            "<investigation_report>\n"
            f"{investigation_block}\n"
            "</investigation_report>\n\n"
            f"{task_instructions}"
        )
