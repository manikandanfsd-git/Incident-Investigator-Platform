"""Assembles the complete prompt sent to the AI provider from an InvestigationContext.

PromptBuilder is the only thing that knows how the system prompt, evidence, and
JSON schema are combined. Callers (the investigation service) and the AI client
never see an InvestigationContext directly — only the finished PromptPayload —
so prompt structure can change without touching either of those layers.
"""

from abc import ABC, abstractmethod

from app.models.investigation_context import InvestigationContext
from app.models.prompt_payload import PromptPayload
from app.prompts.context_formatter import ContextFormatter
from app.prompts.evidence_formatter import EvidenceFormatter
from app.prompts.instructions import ANALYSIS_INSTRUCTIONS, OUTPUT_FORMAT_INSTRUCTIONS, UNTRUSTED_DATA_NOTICE
from app.prompts.json_schema_provider import JsonSchemaProvider
from app.prompts.system_prompt_provider import SystemPromptProvider


class PromptBuilder(ABC):
    @abstractmethod
    def build(self, context: InvestigationContext) -> PromptPayload:
        raise NotImplementedError


class ClaudeInvestigationPromptBuilder(PromptBuilder):
    def __init__(
        self,
        system_prompt_provider: SystemPromptProvider,
        json_schema_provider: JsonSchemaProvider,
        context_formatter: ContextFormatter,
        evidence_formatter: EvidenceFormatter,
    ):
        self._system_prompt_provider = system_prompt_provider
        self._json_schema_provider = json_schema_provider
        self._context_formatter = context_formatter
        self._evidence_formatter = evidence_formatter

    def build(self, context: InvestigationContext) -> PromptPayload:
        return PromptPayload(
            system_prompt=self._build_system_prompt(),
            user_prompt=self._build_user_prompt(context),
        )

    def _build_system_prompt(self) -> str:
        persona_and_rules = self._system_prompt_provider.build()
        schema_text = self._json_schema_provider.build_schema_text()
        return (
            f"{persona_and_rules}\n\n"
            f"{OUTPUT_FORMAT_INSTRUCTIONS}\n\n"
            f"JSON Schema you must conform to exactly:\n{schema_text}"
        )

    def _build_user_prompt(self, context: InvestigationContext) -> str:
        incident_block = self._context_formatter.format(context)
        critical_events_block = self._evidence_formatter.format_critical_events(context.critical_events)
        timeline_block = self._evidence_formatter.format_timeline(context.timeline)
        return (
            f"{UNTRUSTED_DATA_NOTICE}\n\n"
            "<uploaded_log_data>\n"
            "## Incident Context\n"
            f"{incident_block}\n\n"
            "## Critical Events Detected\n"
            f"{critical_events_block}\n\n"
            "## Full Chronological Timeline\n"
            f"{timeline_block}\n"
            "</uploaded_log_data>\n\n"
            f"{ANALYSIS_INSTRUCTIONS}"
        )
