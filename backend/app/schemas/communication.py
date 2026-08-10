"""The strict JSON contract Claude must return for stakeholder communications.

Mirrors investigation_report.py exactly: camelCase on the wire via CamelModel,
snake_case in Python, and the JSON schema handed to Claude is generated directly
from these models — so the prompt can never drift from the validator.

Every draft is plain prose in a single field per audience, because the UI renders
one editable textarea per communication. Splitting each required content point
into its own structured field would fight free-form editing, which is the whole
point of the Communication Hub.
"""

from pydantic import Field

from app.core.constants import CommunicationAudience
from app.schemas.investigation_report import CamelModel


class ClientCommunication(CamelModel):
    """External customer email. Subject and body are separate deliverables —
    a real email draft needs a subject line the user can edit independently."""

    subject_line: str = Field(description="Email subject line, professional and non-alarming.")
    email_body: str = Field(
        description=(
            "Full customer-facing email body covering, in order: issue summary, current "
            "status, business impact, resolution status, any customer action required, "
            "next steps, and a closing message."
        )
    )


class SingleBodyCommunication(CamelModel):
    """One free-form message body.

    Shared by the engineering, executive, and support audiences — their shapes are
    identical, so they share one model rather than three duplicate classes. What
    differs between them is the prompt instructions, not the response structure.
    """

    body: str = Field(description="The complete communication text for this audience.")


class StatusPageCommunication(CamelModel):
    """The four canonical public status-page lifecycle updates, each posted at a
    different point in the incident, so each is its own editable field."""

    investigating: str = Field(description="Posted when the issue is first detected.")
    identified: str = Field(description="Posted once the cause is known.")
    monitoring: str = Field(description="Posted once a fix is applied and being watched.")
    resolved: str = Field(description="Posted once the incident is fully closed.")


class CommunicationBundle(CamelModel):
    """All five stakeholder communications, produced by a single AI call.

    Bundling them mirrors how InvestigationReport already packs many sections into
    one schema-validated response: one call, one validation, five drafts.
    """

    client: ClientCommunication
    engineering: SingleBodyCommunication
    executive: SingleBodyCommunication
    support: SingleBodyCommunication
    status_page: StatusPageCommunication


class CommunicationDraft(CamelModel):
    """A single regenerated communication, tagged with its audience.

    The tag lets the frontend discriminate the union without inspecting field
    names, and keeps the regenerate response self-describing.
    """

    audience: CommunicationAudience
    communication: ClientCommunication | SingleBodyCommunication | StatusPageCommunication


# Maps each audience to the response model Claude must return when regenerating
# just that one communication. Used to derive the per-audience JSON schema and to
# validate the response — the same single-source-of-truth approach the bundle uses.
AUDIENCE_RESPONSE_MODELS: dict[CommunicationAudience, type[CamelModel]] = {
    CommunicationAudience.CLIENT: ClientCommunication,
    CommunicationAudience.ENGINEERING: SingleBodyCommunication,
    CommunicationAudience.EXECUTIVE: SingleBodyCommunication,
    CommunicationAudience.SUPPORT: SingleBodyCommunication,
    CommunicationAudience.STATUS_PAGE: StatusPageCommunication,
}
