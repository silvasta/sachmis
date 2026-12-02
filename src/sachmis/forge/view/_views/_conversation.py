"""
Atomic View Mixins for Conversation Entities

- Protocols type `self` without injecting attributes into the class MRO

"""

__all__: list[str] = [
    "ConversationStrMixin",
    "PromptCliMixin",
    "ResponseCliMixin",
    "UsageCliMixin",
]

from collections.abc import Mapping, Sequence
from typing import Any, Protocol

from sstcore.forge.view.factory import dto_factory as _dto
from sstcore.port.event.dto import PanelDTO, TableDTO


class _ConversationLike(Protocol):
    @property
    def sprout_id(self) -> int: ...
    @property
    def topic(self) -> str: ...


class _ArboTextLike(Protocol):
    @property
    def arbo_location(self) -> str: ...
    @property
    def content(self) -> str: ...


class _UsageLike(Protocol):
    @property
    def as_cols(self) -> Mapping[str, Sequence[Any]]: ...


class ConversationStrMixin:
    """Plain-text label identifying sprout and topic."""

    def __str__(self: _ConversationLike) -> str:  # ty:ignore[incompatible-method-override]
        return f"{type(self).__name__}_{self.sprout_id} - {self.topic}"


class PromptCliMixin:
    """Compact markdown panel for a Prompt."""

    def __cli__(self: _ArboTextLike) -> PanelDTO:
        return _dto.panel(
            _dto.md(self.content),
            title=self.arbo_location,
        )


class ResponseCliMixin:
    """Compact markdown panel for a Response (body only)."""

    def __cli__(self: _ArboTextLike) -> PanelDTO:
        return _dto.panel(
            _dto.md(self.content),
            title=self.arbo_location,
        )


class UsageCliMixin:
    """Compact token/cost table for Usage."""

    def __cli__(self: _UsageLike) -> TableDTO:
        return _dto.table.cols(self.as_cols)
