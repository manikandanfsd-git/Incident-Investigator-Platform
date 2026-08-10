"""Derives the JSON schema Claude must return for communications directly from the
Pydantic models that validate the response — the single source of truth.

Mirrors JsonSchemaProvider exactly. The prompt can never drift from the validator,
because it IS the validator's schema.
"""

import json

from app.core.constants import CommunicationAudience
from app.schemas.communication import AUDIENCE_RESPONSE_MODELS, CommunicationBundle


class CommunicationJsonSchemaProvider:
    def build_bundle_schema_text(self) -> str:
        """Schema for the single call that produces all five communications."""
        return self._dump(CommunicationBundle.model_json_schema(by_alias=True))

    def build_single_schema_text(self, audience: CommunicationAudience) -> str:
        """Schema for regenerating one audience's communication on its own."""
        model = AUDIENCE_RESPONSE_MODELS[audience]
        return self._dump(model.model_json_schema(by_alias=True))

    @staticmethod
    def _dump(schema: dict) -> str:
        return json.dumps(schema, indent=2)
