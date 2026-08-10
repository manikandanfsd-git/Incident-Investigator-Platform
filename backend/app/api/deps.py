"""FastAPI dependency providers — the composition root for injectable services."""

from functools import lru_cache

import httpx
from fastapi import Depends, Request

from app.clients.ai_provider import AIProvider
from app.clients.openrouter_claude_provider import OpenRouterClaudeProvider
from app.core.circuit_breaker import CircuitBreaker
from app.core.config import Settings, get_settings
from app.core.constants import CIRCUIT_BREAKER_FAILURE_THRESHOLD, CIRCUIT_BREAKER_RECOVERY_SECONDS
from app.core.exceptions import RateLimitExceededError
from app.core.rate_limiter import RateLimiter
from app.prompts.communication_context_formatter import CommunicationContextFormatter
from app.prompts.communication_json_schema_provider import CommunicationJsonSchemaProvider
from app.prompts.communication_prompt_builder import (
    ClaudeCommunicationPromptBuilder,
    CommunicationPromptBuilder,
)
from app.prompts.communication_system_prompt_provider import CommunicationSystemPromptProvider
from app.prompts.context_formatter import ContextFormatter
from app.prompts.evidence_formatter import EvidenceFormatter
from app.prompts.json_schema_provider import JsonSchemaProvider
from app.prompts.prompt_builder import ClaudeInvestigationPromptBuilder, PromptBuilder
from app.prompts.system_prompt_provider import SystemPromptProvider
from app.services.communication_response_parser import CommunicationResponseParser
from app.services.communication_service import CommunicationService
from app.services.critical_event_extractor import CriticalEventExtractor
from app.services.investigation_context_builder import InvestigationContextBuilder
from app.services.investigation_metrics_builder import InvestigationMetricsBuilder
from app.services.investigation_response_parser import InvestigationResponseParser
from app.services.investigation_service import InvestigationService
from app.services.log_parsing_service import LogParsingService
from app.services.timeline_service import TimelineService


def get_app_settings() -> Settings:
    return get_settings()


@lru_cache
def get_log_parsing_service() -> LogParsingService:
    return LogParsingService(settings=get_settings())


@lru_cache
def get_timeline_service() -> TimelineService:
    return TimelineService()


@lru_cache
def get_critical_event_extractor() -> CriticalEventExtractor:
    return CriticalEventExtractor()


@lru_cache
def get_investigation_context_builder() -> InvestigationContextBuilder:
    return InvestigationContextBuilder()


@lru_cache
def get_http_client() -> httpx.AsyncClient:
    settings = get_settings()
    return httpx.AsyncClient(
        base_url=settings.openrouter_base_url,
        timeout=settings.openrouter_timeout_seconds,
    )


@lru_cache
def get_circuit_breaker() -> CircuitBreaker:
    return CircuitBreaker(
        failure_threshold=CIRCUIT_BREAKER_FAILURE_THRESHOLD,
        recovery_timeout_seconds=CIRCUIT_BREAKER_RECOVERY_SECONDS,
    )


@lru_cache
def get_ai_provider() -> AIProvider:
    """The only place a concrete AI provider is named. Every caller depends on
    the AIProvider interface — swapping providers means changing this line only."""
    return OpenRouterClaudeProvider(
        settings=get_settings(),
        http_client=get_http_client(),
        circuit_breaker=get_circuit_breaker(),
    )


@lru_cache
def get_prompt_builder() -> PromptBuilder:
    return ClaudeInvestigationPromptBuilder(
        system_prompt_provider=SystemPromptProvider(),
        json_schema_provider=JsonSchemaProvider(),
        context_formatter=ContextFormatter(),
        evidence_formatter=EvidenceFormatter(),
    )


@lru_cache
def get_investigation_response_parser() -> InvestigationResponseParser:
    return InvestigationResponseParser()


@lru_cache
def get_investigation_metrics_builder() -> InvestigationMetricsBuilder:
    return InvestigationMetricsBuilder()


@lru_cache
def get_communication_prompt_builder() -> CommunicationPromptBuilder:
    return ClaudeCommunicationPromptBuilder(
        system_prompt_provider=CommunicationSystemPromptProvider(),
        json_schema_provider=CommunicationJsonSchemaProvider(),
        context_formatter=CommunicationContextFormatter(),
    )


@lru_cache
def get_communication_response_parser() -> CommunicationResponseParser:
    return CommunicationResponseParser()


@lru_cache
def get_communication_service() -> CommunicationService:
    """Shares get_ai_provider() — and therefore the same circuit breaker — with the
    investigation flow, since both call the same upstream. If OpenRouter is failing,
    communications should stop calling it too."""
    return CommunicationService(
        prompt_builder=get_communication_prompt_builder(),
        ai_provider=get_ai_provider(),
        response_parser=get_communication_response_parser(),
    )


@lru_cache
def get_rate_limiter() -> RateLimiter:
    settings = get_settings()
    return RateLimiter(
        max_requests=settings.rate_limit_max_requests,
        window_seconds=settings.rate_limit_window_seconds,
    )


def enforce_rate_limit(
    request: Request,
    rate_limiter: RateLimiter = Depends(get_rate_limiter),
    settings: Settings = Depends(get_app_settings),
) -> None:
    """Shared guard for every unauthenticated, paid (real OpenRouter call) route —
    investigate and communications/* all depend on this so the policy can't drift
    between them, and all draw from the same per-IP budget via the one RateLimiter."""
    client_key = request.client.host if request.client else "unknown"
    if not rate_limiter.is_allowed(client_key):
        raise RateLimitExceededError(settings.rate_limit_max_requests, settings.rate_limit_window_seconds)


@lru_cache
def get_investigation_service() -> InvestigationService:
    return InvestigationService(
        log_parsing_service=get_log_parsing_service(),
        timeline_service=get_timeline_service(),
        critical_event_extractor=get_critical_event_extractor(),
        context_builder=get_investigation_context_builder(),
        prompt_builder=get_prompt_builder(),
        ai_provider=get_ai_provider(),
        response_parser=get_investigation_response_parser(),
        metrics_builder=get_investigation_metrics_builder(),
        settings=get_settings(),
    )
