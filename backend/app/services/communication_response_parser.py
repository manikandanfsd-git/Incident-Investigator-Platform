"""Turns an AI provider's raw text response into validated communication models.

Mirrors InvestigationResponseParser: provider-agnostic, reuses the same tolerant
JSON extraction, and raises the same AIMalformedResponseError so the existing
exception handler in main.py maps it to a 502 with no new wiring.
"""

import json
import logging

from pydantic import ValidationError

from app.core.constants import CommunicationAudience
from app.core.exceptions import AIMalformedResponseError
from app.schemas.communication import (
    AUDIENCE_RESPONSE_MODELS,
    CommunicationBundle,
    CommunicationDraft,
)
from app.utils.json_extraction import extract_json_object

logger = logging.getLogger(__name__)


class CommunicationResponseParser:
    def parse_bundle(self, raw_response: str) -> CommunicationBundle:
        data = self._extract(raw_response)
        try:
            return CommunicationBundle.model_validate(data)
        except ValidationError as exc:
            logger.error("AI response JSON did not match the CommunicationBundle schema: %s", exc)
            raise AIMalformedResponseError(
                f"The AI communication response did not match the expected schema: {exc}"
            ) from exc

    def parse_single(self, raw_response: str, audience: CommunicationAudience) -> CommunicationDraft:
        data = self._extract(raw_response)
        model = AUDIENCE_RESPONSE_MODELS[audience]
        try:
            communication = model.model_validate(data)
        except ValidationError as exc:
            logger.error(
                "AI response JSON did not match the %s schema for audience %s: %s",
                model.__name__, audience.value, exc,
            )
            raise AIMalformedResponseError(
                f"The AI communication response did not match the expected schema: {exc}"
            ) from exc

        return CommunicationDraft(audience=audience, communication=communication)

    @staticmethod
    def _extract(raw_response: str) -> dict:
        try:
            return extract_json_object(raw_response)
        except (json.JSONDecodeError, ValueError) as exc:
            logger.error(
                "AI communication response was not valid JSON. First 1000 chars: %s",
                raw_response[:1000],
            )
            raise AIMalformedResponseError(
                "The AI communication response could not be parsed as JSON."
            ) from exc
