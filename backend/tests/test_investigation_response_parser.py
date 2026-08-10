import json

import pytest

from app.core.exceptions import AIMalformedResponseError
from app.services.investigation_response_parser import InvestigationResponseParser

_VALID_REPORT = {
    "summary": "A deploy broke the connection pool.",
    "severity": "CRITICAL",
    "confidence": 0.9,
    "timeline": [],
    "rootCause": {
        "summary": "Unbounded connection pool.",
        "explanation": "Details here.",
        "contributingFactors": [],
    },
    "evidence": [],
    "affectedServices": ["checkout"],
    "businessImpact": "Checkout was down for 10 minutes.",
    "immediateActions": [],
    "longTermRecommendations": [],
    "preventiveMeasures": [],
    "postmortem": "Full writeup.",
}


def test_parses_valid_json_into_investigation_report():
    report = InvestigationResponseParser().parse(json.dumps(_VALID_REPORT))
    assert report.summary == "A deploy broke the connection pool."
    assert report.severity.value == "CRITICAL"
    assert report.confidence == 0.9


def test_parses_json_wrapped_in_markdown_fences():
    text = f"```json\n{json.dumps(_VALID_REPORT)}\n```"
    report = InvestigationResponseParser().parse(text)
    assert report.summary == _VALID_REPORT["summary"]


def test_raises_ai_malformed_response_error_on_invalid_json():
    with pytest.raises(AIMalformedResponseError):
        InvestigationResponseParser().parse("not json at all, sorry")


def test_raises_ai_malformed_response_error_on_missing_required_field():
    incomplete = dict(_VALID_REPORT)
    del incomplete["severity"]

    with pytest.raises(AIMalformedResponseError):
        InvestigationResponseParser().parse(json.dumps(incomplete))


def test_raises_ai_malformed_response_error_on_invalid_severity_value():
    bad = dict(_VALID_REPORT)
    bad["severity"] = "SUPER_CRITICAL"

    with pytest.raises(AIMalformedResponseError):
        InvestigationResponseParser().parse(json.dumps(bad))
