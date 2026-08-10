"""Covers the deterministic prompt-assembly logic — no AI calls.

The behaviour that matters here is that build_all and build_single are driven by the
same AUDIENCE_INSTRUCTIONS registry, so an audience's rules can never say one thing
in the bundled prompt and something different in a regeneration.
"""

from datetime import datetime, timezone

import pytest

from app.core.constants import EXECUTIVE_COMMUNICATION_MAX_WORDS, CommunicationAudience
from app.prompts.communication_context_formatter import CommunicationContextFormatter
from app.prompts.communication_json_schema_provider import CommunicationJsonSchemaProvider
from app.prompts.communication_prompt_builder import ClaudeCommunicationPromptBuilder
from app.prompts.communication_system_prompt_provider import CommunicationSystemPromptProvider
from app.prompts.communication_templates import AUDIENCE_INSTRUCTIONS
from app.schemas.api_models import IncidentInfo
from app.schemas.investigation_report import InvestigationReport

_REPORT_PAYLOAD = {
    "summary": "A deploy omitted the connection pool limit.",
    "severity": "CRITICAL",
    "confidence": 0.97,
    "timeline": [
        {
            "timestamp": "2026-08-05T14:12:00Z",
            "event": "Deployment started",
            "service": "deploy-agent",
            "severity": "INFO",
        }
    ],
    "rootCause": {
        "summary": "Unbounded connection pool.",
        "explanation": "The pool had no upper bound after the deploy.",
        "contributingFactors": ["No preflight validation"],
    },
    "evidence": [
        {
            "description": "Deployment start",
            "source": "application.log:7",
            "timestamp": None,
            "snippet": "Deployment started: checkout-service v2.4.0",
        }
    ],
    "affectedServices": ["checkout-service"],
    "businessImpact": "Checkout was unavailable for roughly 10 minutes.",
    "immediateActions": ["Verify the rollback completed"],
    "longTermRecommendations": ["Add a deployment preflight check"],
    "preventiveMeasures": ["Validate env vars in CI"],
    "postmortem": "## Postmortem\nFull narrative.",
}


@pytest.fixture
def incident() -> IncidentInfo:
    return IncidentInfo(
        title="Checkout Service Outage",
        description="Checkout failures starting 14:15 UTC.",
        source_files=["application.log", "database.log"],
        total_log_entries=97,
        time_range_start=datetime(2026, 8, 5, 14, 10, tzinfo=timezone.utc),
        time_range_end=datetime(2026, 8, 5, 14, 30, tzinfo=timezone.utc),
        services_seen=["checkout-service", "db-primary"],
    )


@pytest.fixture
def report() -> InvestigationReport:
    return InvestigationReport.model_validate(_REPORT_PAYLOAD)


@pytest.fixture
def builder() -> ClaudeCommunicationPromptBuilder:
    return ClaudeCommunicationPromptBuilder(
        system_prompt_provider=CommunicationSystemPromptProvider(),
        json_schema_provider=CommunicationJsonSchemaProvider(),
        context_formatter=CommunicationContextFormatter(),
    )


def test_build_all_includes_every_audiences_instructions(builder, incident, report):
    payload = builder.build_all(incident, report)

    for build_instructions in AUDIENCE_INSTRUCTIONS.values():
        assert build_instructions() in payload.system_prompt


def test_build_all_demands_every_bundle_field(builder, incident, report):
    payload = builder.build_all(incident, report)

    for field in ("client", "engineering", "executive", "support", "statusPage"):
        assert f'"{field}"' in payload.system_prompt


@pytest.mark.parametrize("audience", list(CommunicationAudience))
def test_build_single_includes_only_the_requested_audience(builder, incident, report, audience):
    payload = builder.build_single(incident, report, audience)

    assert AUDIENCE_INSTRUCTIONS[audience]() in payload.system_prompt
    for other, build_instructions in AUDIENCE_INSTRUCTIONS.items():
        if other is not audience:
            assert build_instructions() not in payload.system_prompt


@pytest.mark.parametrize("audience", list(CommunicationAudience))
def test_build_single_reuses_the_same_instruction_text_as_build_all(
    builder, incident, report, audience
):
    """The anti-duplication guarantee: one registry, one copy of each audience's rules."""
    bundled = builder.build_all(incident, report)
    single = builder.build_single(incident, report, audience)
    shared_instructions = AUDIENCE_INSTRUCTIONS[audience]()

    assert shared_instructions in bundled.system_prompt
    assert shared_instructions in single.system_prompt


def test_executive_instructions_state_the_word_limit(builder, incident, report):
    payload = builder.build_single(incident, report, CommunicationAudience.EXECUTIVE)

    assert str(EXECUTIVE_COMMUNICATION_MAX_WORDS) in payload.system_prompt


def test_client_instructions_forbid_technical_detail(builder, incident, report):
    payload = builder.build_single(incident, report, CommunicationAudience.CLIENT)

    assert "Strictly forbidden" in payload.system_prompt
    assert "stack traces" in payload.system_prompt


def test_user_prompt_wraps_the_investigation_in_untrusted_data_delimiters(
    builder, incident, report
):
    payload = builder.build_all(incident, report)

    assert "<investigation_report>" in payload.user_prompt
    assert "</investigation_report>" in payload.user_prompt
    assert payload.user_prompt.index("<investigation_report>") < payload.user_prompt.index(
        "</investigation_report>"
    )


def test_user_prompt_carries_the_finished_findings(builder, incident, report):
    payload = builder.build_all(incident, report)

    assert "Checkout Service Outage" in payload.user_prompt
    assert "Unbounded connection pool." in payload.user_prompt
    assert "Checkout was unavailable for roughly 10 minutes." in payload.user_prompt
    assert "CRITICAL" in payload.user_prompt


def test_prompt_instructs_against_reinvestigating(builder, incident, report):
    payload = builder.build_all(incident, report)

    assert "COMPLETE and AUTHORITATIVE" in payload.system_prompt


def test_single_schema_is_narrower_than_the_bundle_schema(builder, incident, report):
    bundled = builder.build_all(incident, report)
    single = builder.build_single(incident, report, CommunicationAudience.EXECUTIVE)

    assert len(single.system_prompt) < len(bundled.system_prompt)
