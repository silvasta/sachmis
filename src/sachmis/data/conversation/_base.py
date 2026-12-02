"""
Provide shared attributes and namespace for Prompt and Response

- Handle id and basic file system management

"""

__all__: list[str] = [
    "Conversation",
]

import uuid
from enum import StrEnum, auto

from pydantic import BaseModel, Field


class ConversationGuard(StrEnum):
    """
    Monitor the early creation of Prompt and Response

    - Allow creation with invalid ID
    - Defuse unsuccessful Termination
    - Raise at invalid write attempt

    """

    VALID = auto()
    INVALID = auto()


class Conversation(BaseModel):
    """Prepare Base for all Prompts and Responses"""

    # AI_QUESTION: why using str or UUID?
    unique_id: uuid.UUID = Field(default_factory=lambda: uuid.uuid4())

    topic: str
    guard: ConversationGuard = ConversationGuard.INVALID
    tree_id: int = 0
    sprout_id: int = 0

    @property
    def content(self):
        return self._prepare_content()

    @property
    def stem_args(self) -> tuple:
        return self._stem_args()

    @property
    def arbo_location(self) -> str:
        return f"Tree[{self.tree_id}] Sprout[{self.sprout_id}]"

    def _prepare_content(self) -> str:
        raise NotImplementedError

    def _stem_args(self):
        raise NotImplementedError
