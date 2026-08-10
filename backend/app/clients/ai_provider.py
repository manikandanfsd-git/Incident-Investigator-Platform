"""The provider-agnostic AI abstraction.

The rest of the application depends only on this interface, never on a
concrete provider. Swapping Claude-via-OpenRouter for Gemini or GPT later
means adding one new class here and rebinding the DI provider in api/deps.py
— no business logic changes.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass

from app.models.prompt_payload import PromptPayload


@dataclass(frozen=True)
class AIResponse:
    """Generated text plus provider-reported usage information."""

    content: str
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None
    cached_tokens: int | None = None
    cost: float | None = None


class AIProvider(ABC):
    @abstractmethod
    async def generate_investigation(self, prompt: PromptPayload) -> AIResponse:
        """Send the prompt to the model and return its raw text response.

        The response is expected to be a JSON document per PromptPayload's
        instructions, but this layer does not parse or validate it — that is
        the investigation service's job, since it applies identically
        regardless of which provider produced the text.
        """
        raise NotImplementedError

    @abstractmethod
    async def generate_communications(self, prompt: PromptPayload) -> AIResponse:
        """Send a stakeholder-communication prompt and return its raw text response.

        Kept as a distinct method from generate_investigation rather than one
        generic call so each generation task stays independently observable and
        independently tunable (a provider could route them to different models or
        token budgets) without callers knowing. Parsing and validation belong to
        the communication service, for the same reason as above.
        """
        raise NotImplementedError
