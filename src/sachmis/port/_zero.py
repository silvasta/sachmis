"""
Global Helper Definitions

-
"""

__all__: list[str] = [
    "uid_field",
    "utc_field",
]


from datetime import UTC, datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


def uid_field() -> UUID:
    return Field(default_factory=lambda: uuid4())


def utc_field() -> datetime:
    return Field(default_factory=lambda: datetime.now(UTC))


class Conversation(BaseModel):
    id: UUID = uid_field()
    last: datetime = utc_field()
