"""POST /api/communications/* — stakeholder communication drafting.

The natural continuation of an investigation: /api/investigate establishes what
happened, these routes translate it for each audience. They are deliberately
separate endpoints rather than an extension of /api/investigate, which keeps that
endpoint's contract and cost unchanged and lets drafting be requested on demand.

These routes generate drafts only. Nothing is sent anywhere — see
clients/communication_channel.py for the future delivery seam.
"""

from fastapi import APIRouter, Depends

from app.api.deps import enforce_rate_limit, get_communication_service
from app.schemas.api_models import (
    CommunicationGenerationRequest,
    CommunicationRegenerationRequest,
)
from app.schemas.communication import CommunicationBundle, CommunicationDraft
from app.services.communication_service import CommunicationService

router = APIRouter(
    tags=["communications"], prefix="/communications", dependencies=[Depends(enforce_rate_limit)]
)


@router.post("/generate", response_model=CommunicationBundle)
async def generate_communications(
    body: CommunicationGenerationRequest,
    communication_service: CommunicationService = Depends(get_communication_service),
) -> CommunicationBundle:
    """Draft all five stakeholder communications in a single AI call."""
    return await communication_service.generate_all(body.incident, body.report)


@router.post("/regenerate", response_model=CommunicationDraft)
async def regenerate_communication(
    body: CommunicationRegenerationRequest,
    communication_service: CommunicationService = Depends(get_communication_service),
) -> CommunicationDraft:
    """Redraft one audience's communication, on explicit user request."""
    return await communication_service.regenerate(body.incident, body.report, body.audience)
