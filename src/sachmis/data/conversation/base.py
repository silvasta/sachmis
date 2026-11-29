"""
Provide shared attributes and namespace for Prompt and Response

- Handle id and basic file system management

"""

from enum import StrEnum, auto

from sstcore.utils.view.mixin.log import PydanticDataMixin

__all__: list[str] = [
    "Conversation",
]

import uuid
from typing import Any

from boltons.strutils import slugify
from pydantic import BaseModel, Field, model_validator


class ConversationGuard(StrEnum):
    """
    Monitor the early creation of Prompt and Response

    - Allow creation with invalid ID
    - Defuse unsuccessful Termination
    - Raise at invalid write attempt

    """

    VALID = auto()
    INVALID = auto()


class Conversation(PydanticDataMixin, BaseModel):
    """Prepare Base for all Prompts and Responses"""

    unique_id: str = Field(default_factory=lambda: str(uuid.uuid4()))

    topic: str
    guard: ConversationGuard = ConversationGuard.INVALID
    tree_id: int = 0
    sprout_id: int = 0

    @property
    def content(self):
        return self._prepare_content()

    def _prepare_content(self) -> str:
        raise NotImplementedError

    @property
    def stem_args(self) -> tuple:
        return self._stem_args()

    def _stem_args(self):
        raise NotImplementedError

    def arbo_location(self) -> str:
        return f"Tree[{self.tree_id}] Sprout[{self.sprout_id}]"

    def __str__(self) -> str:
        return f"{type(self).__name__}_{self.sprout_id} - {self.topic}"
