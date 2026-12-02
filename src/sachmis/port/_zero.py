"""
Global Helper Definitions

-
"""

__all__: list[str] = [
    "uid_field",
]


import uuid

from pydantic import BaseModel, Field


def uid_field() -> uuid.UUID:
    return Field(default_factory=lambda: uuid.uuid4())


class Conversation(BaseModel):
    id = uid_field()
