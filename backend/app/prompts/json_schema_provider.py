"""Derives the JSON schema Claude must return directly from the InvestigationReport
Pydantic model — the single source of truth. The prompt can never drift from the
model that ultimately validates the response, because it IS that model's schema.
"""

import json

from app.schemas.investigation_report import InvestigationReport


class JsonSchemaProvider:
    def build_schema_text(self) -> str:
        schema = InvestigationReport.model_json_schema(by_alias=True)
        return json.dumps(schema, indent=2)
