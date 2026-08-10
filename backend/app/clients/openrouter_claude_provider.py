"""OpenRouter implementation of AIProvider, calling Claude Sonnet.

Production-grade concerns handled here (and only here — everything above this
layer works against the AIProvider interface and never sees them):
  - exponential backoff with jitter, retrying only transient status codes
  - a circuit breaker that stops hammering a failing upstream
  - Anthropic prompt-caching breakpoint on the system prompt once it's long
    enough to matter
  - structured observability logging (latency, token usage, cache hit rate)
"""

import asyncio
import logging
import time

import httpx

from app.core.circuit_breaker import CircuitBreaker, CircuitBreakerOpenError
from app.core.config import Settings
from app.core.constants import (
    AI_COMPLETION_TEMPERATURE,
    AI_MAX_OUTPUT_TOKENS,
    NON_RETRYABLE_STATUS_CODES,
    OPENROUTER_CHAT_COMPLETIONS_PATH,
    PROMPT_CACHE_TOKEN_THRESHOLD,
    RETRY_BASE_DELAY_SECONDS,
    RETRY_MAX_DELAY_SECONDS,
    RETRYABLE_STATUS_CODES,
)
from app.core.exceptions import AIClientError, AITimeoutError
from app.clients.ai_provider import AIProvider, AIResponse
from app.models.prompt_payload import PromptPayload
from app.utils.backoff import compute_backoff_delay_seconds
from app.utils.token_estimator import estimate_token_count

logger = logging.getLogger(__name__)


class OpenRouterClaudeProvider(AIProvider):
    def __init__(self, settings: Settings, http_client: httpx.AsyncClient, circuit_breaker: CircuitBreaker):
        self._settings = settings
        self._http_client = http_client
        self._circuit_breaker = circuit_breaker

    async def generate_investigation(self, prompt: PromptPayload) -> AIResponse:
        return await self._generate(prompt, task="investigation")

    async def generate_communications(self, prompt: PromptPayload) -> AIResponse:
        return await self._generate(prompt, task="communications")

    async def _generate(self, prompt: PromptPayload, task: str) -> AIResponse:
        """The shared request lifecycle: circuit breaker, retry with backoff, observability.

        None of it is specific to what the prompt asks for, so every generation task
        goes through this one path rather than duplicating the loop per task. `task`
        is carried purely for log correlation.
        """
        try:
            self._circuit_breaker.before_call()
        except CircuitBreakerOpenError as exc:
            raise AIClientError(str(exc)) from exc

        max_attempts = self._settings.openrouter_max_retries + 1
        last_error: Exception | None = None

        for attempt in range(1, max_attempts + 1):
            try:
                content = await self._send_once(prompt, attempt, task)
            except _RetryableFailure as exc:
                last_error = exc.__cause__ or exc
                if attempt >= max_attempts:
                    self._circuit_breaker.record_failure()
                    self._raise_final_error(exc, last_error)
                delay = compute_backoff_delay_seconds(attempt, RETRY_BASE_DELAY_SECONDS, RETRY_MAX_DELAY_SECONDS)
                logger.warning(
                    "OpenRouter %s call failed (attempt %d/%d): %s — retrying in %.2fs",
                    task, attempt, max_attempts, exc, delay,
                )
                await asyncio.sleep(delay)
                continue
            else:
                self._circuit_breaker.record_success()
                return content

        # Unreachable in practice — the loop always returns or raises above.
        self._circuit_breaker.record_failure()
        raise AIClientError("Exhausted retries calling OpenRouter.") from last_error

    async def _send_once(self, prompt: PromptPayload, attempt: int, task: str) -> AIResponse:
        request_body = self._build_request_body(prompt)
        started_at = time.monotonic()

        try:
            response = await self._http_client.post(
                OPENROUTER_CHAT_COMPLETIONS_PATH,
                json=request_body,
                headers=self._build_headers(),
            )
        except httpx.TimeoutException as exc:
            raise _RetryableFailure("timed out waiting for OpenRouter") from exc
        except httpx.HTTPError as exc:
            raise _RetryableFailure(f"network error calling OpenRouter: {exc}") from exc

        elapsed_seconds = time.monotonic() - started_at

        if response.status_code in NON_RETRYABLE_STATUS_CODES:
            logger.error("OpenRouter rejected the request (%d): %s", response.status_code, response.text[:2000])
            raise AIClientError(f"OpenRouter rejected the request (status {response.status_code}).")

        if response.status_code in RETRYABLE_STATUS_CODES or response.status_code >= 500:
            logger.warning(
                "OpenRouter returned a transient error (%d): %s", response.status_code, response.text[:2000]
            )
            raise _RetryableFailure(
                f"OpenRouter returned a transient error ({response.status_code})"
            ) from AIClientError(f"OpenRouter returned a transient error (status {response.status_code}).")

        if response.status_code != 200:
            logger.error(
                "OpenRouter returned an unexpected status (%d): %s", response.status_code, response.text[:2000]
            )
            raise AIClientError(f"OpenRouter returned an unexpected status (status {response.status_code}).")

        data = response.json()
        self._log_observability(data, elapsed_seconds, attempt, task)
        return self._build_ai_response(data)

    def _build_headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._settings.openrouter_api_key}",
            "Content-Type": "application/json",
        }

    def _build_request_body(self, prompt: PromptPayload) -> dict:
        return {
            "model": self._settings.openrouter_model,
            "messages": [
                {"role": "system", "content": self._build_system_content(prompt.system_prompt)},
                {"role": "user", "content": prompt.user_prompt},
            ],
            "temperature": AI_COMPLETION_TEMPERATURE,
            "max_tokens": AI_MAX_OUTPUT_TOKENS,
            "response_format": {"type": "json_object"},
        }

    @staticmethod
    def _build_system_content(system_prompt: str) -> str | list[dict]:
        if estimate_token_count(system_prompt) < PROMPT_CACHE_TOKEN_THRESHOLD:
            return system_prompt
        return [
            {
                "type": "text",
                "text": system_prompt,
                "cache_control": {"type": "ephemeral"},
            }
        ]

    @staticmethod
    def _build_ai_response(data: dict) -> AIResponse:
        try:
            content = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            logger.error("OpenRouter response had an unexpected shape: %s", data)
            raise AIClientError("OpenRouter returned a response in an unexpected shape.") from exc

        usage = data.get("usage", {})
        return AIResponse(
            content=content,
            prompt_tokens=usage.get("prompt_tokens"),
            completion_tokens=usage.get("completion_tokens"),
            total_tokens=usage.get("total_tokens"),
            cached_tokens=usage.get("prompt_tokens_details", {}).get("cached_tokens"),
            cost=usage.get("cost"),
        )

    @staticmethod
    def _log_observability(data: dict, elapsed_seconds: float, attempt: int, task: str) -> None:
        usage = data.get("usage", {})
        logger.info(
            "OpenRouter %s call succeeded on attempt %d in %.2fs | prompt_tokens=%s "
            "completion_tokens=%s total_tokens=%s cached_tokens=%s model=%s",
            task,
            attempt,
            elapsed_seconds,
            usage.get("prompt_tokens"),
            usage.get("completion_tokens"),
            usage.get("total_tokens"),
            usage.get("prompt_tokens_details", {}).get("cached_tokens"),
            data.get("model"),
        )

    @staticmethod
    def _raise_final_error(failure: "_RetryableFailure", cause: Exception | None) -> None:
        if isinstance(cause, httpx.TimeoutException):
            raise AITimeoutError(str(failure)) from failure
        raise AIClientError(str(failure)) from failure


class _RetryableFailure(Exception):
    """Internal signal for a failure the retry loop should act on."""
