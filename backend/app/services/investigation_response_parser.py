"""Turns an AI provider's raw text response into a validated InvestigationReport.

Deliberately provider-agnostic: this is the "Receive JSON -> Validate JSON"
step from the application flow, and it applies identically no matter which
AIProvider produced the text.
"""

import json
import logging

from pydantic import ValidationError

from app.core.exceptions import AIMalformedResponseError
from app.schemas.investigation_report import InvestigationReport
from app.utils.json_extraction import extract_json_object

logger = logging.getLogger(__name__)


class InvestigationResponseParser:
    def parse(self, raw_response: str) -> InvestigationReport:
        try:
            data = extract_json_object(raw_response)
        except (json.JSONDecodeError, ValueError) as exc:
            logger.error("AI response was not valid JSON. First 1000 chars: %s", raw_response[:1000])
            raise AIMalformedResponseError("The AI response could not be parsed as JSON.") from exc

        try:
            return InvestigationReport.model_validate(data)
        except ValidationError as exc:
            logger.error("AI response JSON did not match the InvestigationReport schema: %s", exc)
            raise AIMalformedResponseError(
                f"The AI response did not match the expected schema: {exc}"
            ) from exc
