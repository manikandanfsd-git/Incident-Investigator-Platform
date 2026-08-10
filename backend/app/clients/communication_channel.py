"""The delivery abstraction for stakeholder communications.

DELIBERATELY UNIMPLEMENTED. This platform generates editable drafts and does not
send anything anywhere — no email provider, no chat integration, by design.

This interface exists so that when delivery is added later (Microsoft Outlook,
Gmail, Slack, Microsoft Teams, Jira), it slots in as a new class implementing this
ABC plus one binding in api/deps.py — with no change to CommunicationService, the
prompt templates, or the routes. Generation and delivery stay separate concerns:
CommunicationService's job ends when a draft exists.

There is intentionally no concrete implementation and no DI binding for this yet.
Adding one now would be speculative infrastructure for a feature that is explicitly
out of scope.
"""

from abc import ABC, abstractmethod

from app.core.constants import CommunicationAudience
from app.schemas.communication import CommunicationDraft


class CommunicationChannel(ABC):
    """One delivery destination for a finished communication draft."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Stable identifier for this channel, e.g. 'outlook' or 'slack'."""
        raise NotImplementedError

    @abstractmethod
    def supports(self, audience: CommunicationAudience) -> bool:
        """Whether this channel is an appropriate destination for the given audience.

        Not every channel fits every audience — a status page update does not belong
        in a customer email thread, and an engineering writeup does not belong on a
        public status page. Delivery orchestration can use this to route correctly
        instead of hardcoding audience-to-channel rules at the call site.
        """
        raise NotImplementedError

    @abstractmethod
    async def send(self, draft: CommunicationDraft, recipients: list[str]) -> None:
        """Deliver the draft. Implementations own their own auth, retries, and rate limits."""
        raise NotImplementedError
