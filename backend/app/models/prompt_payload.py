"""The finished prompt handed from PromptBuilder to an AIProvider.

Kept in app.models (the neutral domain layer) so that neither prompts/ nor
clients/ needs to depend on the other's package.
"""

from pydantic import BaseModel


class PromptPayload(BaseModel):
    system_prompt: str
    user_prompt: str
