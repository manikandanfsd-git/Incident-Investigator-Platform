import json

import pytest

from app.core.constants import CommunicationAudience
from app.core.exceptions import AIMalformedResponseError
from app.schemas.communication import (
    ClientCommunication,
    SingleBodyCommunication,
    StatusPageCommunication,
)
from app.services.communication_response_parser import CommunicationResponseParser

_VALID_BUNDLE = {
    "client": {
        "subjectLine": "Service disruption on August 5",
        "emailBody": "We experienced a brief disruption to checkout.",
    },
    "engineering": {"body": "## Summary\nConnection pool exhausted."},
    "executive": {"body": "Checkout was unavailable for 10 minutes."},
    "support": {"body": "## Known Symptoms\nCheckout errors."},
    "statusPage": {
        "investigating": "We are investigating reports of checkout errors.",
        "identified": "We have identified the cause.",
        "monitoring": "A fix has been applied and we are monitoring.",
        "resolved": "This incident has been resolved.",
    },
}


def test_parses_valid_bundle():
    bundle = CommunicationResponseParser().parse_bundle(json.dumps(_VALID_BUNDLE))

    assert bundle.client.subject_line == "Service disruption on August 5"
    assert bundle.engineering.body.startswith("## Summary")
    assert bundle.status_page.resolved == "This incident has been resolved."


def test_parses_bundle_wrapped_in_markdown_fences():
    text = f"```json\n{json.dumps(_VALID_BUNDLE)}\n```"

    bundle = CommunicationResponseParser().parse_bundle(text)

    assert bundle.executive.body == "Checkout was unavailable for 10 minutes."


def test_raises_on_bundle_that_is_not_json():
    with pytest.raises(AIMalformedResponseError):
        CommunicationResponseParser().parse_bundle("here are your communications!")


def test_raises_when_bundle_is_missing_an_audience():
    incomplete = dict(_VALID_BUNDLE)
    del incomplete["support"]

    with pytest.raises(AIMalformedResponseError):
        CommunicationResponseParser().parse_bundle(json.dumps(incomplete))


def test_raises_when_status_page_is_missing_a_lifecycle_update():
    partial = json.loads(json.dumps(_VALID_BUNDLE))
    del partial["statusPage"]["monitoring"]

    with pytest.raises(AIMalformedResponseError):
        CommunicationResponseParser().parse_bundle(json.dumps(partial))


@pytest.mark.parametrize(
    ("audience", "payload", "expected_type"),
    [
        (
            CommunicationAudience.CLIENT,
            {"subjectLine": "Update", "emailBody": "Body text."},
            ClientCommunication,
        ),
        (CommunicationAudience.ENGINEERING, {"body": "Tech detail."}, SingleBodyCommunication),
        (CommunicationAudience.EXECUTIVE, {"body": "Business detail."}, SingleBodyCommunication),
        (CommunicationAudience.SUPPORT, {"body": "Agent detail."}, SingleBodyCommunication),
        (
            CommunicationAudience.STATUS_PAGE,
            {
                "investigating": "a",
                "identified": "b",
                "monitoring": "c",
                "resolved": "d",
            },
            StatusPageCommunication,
        ),
    ],
)
def test_parse_single_returns_the_right_model_per_audience(audience, payload, expected_type):
    draft = CommunicationResponseParser().parse_single(json.dumps(payload), audience)

    assert draft.audience is audience
    assert isinstance(draft.communication, expected_type)


def test_parse_single_raises_when_payload_shape_does_not_match_the_audience():
    # A client-shaped payload cannot satisfy the status page's four required fields.
    client_payload = json.dumps({"subjectLine": "Update", "emailBody": "Body."})

    with pytest.raises(AIMalformedResponseError):
        CommunicationResponseParser().parse_single(
            client_payload, CommunicationAudience.STATUS_PAGE
        )
