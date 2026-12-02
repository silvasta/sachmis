"""
Atomic View Mixins for Arboreal Entities

- 1 class = 1 dunder (__rich__, __str__, __cli__, __log__)
  (skip __repr__ as Pydantic.__repr__ is out of the box amazing)

"""

__all__: list[str] = [
    "ArboRichMixin",
    "ArboStrMixin",
    "ArboCliMixin",
    "ArboLogMixin",
]


from sstcore.brick.color.box import Colors
from sstcore.forge.view.factory import dto_factory as _dto
from sstcore.port.event.dto import LineDTO, LogDTO

_c = Colors()


class ArboRichMixin:
    """Colorized short label for CLI headers and UI prints."""

    def __rich__(self) -> str:
        return _rich_label(self)


class ArboStrMixin:
    """Plain-text summary safe for logs and f-strings."""

    def __str__(self) -> str:  # TODO:
        return f"{type(self).__name__}(local_id={_local_id(self)})"


class ArboCliMixin:
    """Compact single-line CLI view for generic Arboreals."""

    def __cli__(self) -> LineDTO:  # TODO: Line??
        return _dto.line(_rich_label(self))


class ArboLogMixin:
    """Structured log payload for Arboreal nodes."""

    def __log__(self) -> LogDTO:  # TODO: same info as repr, maybe Kwargs.vars
        return _dto.log(
            f"{self}",
            extra={"local_id": _local_id(self)},
        )


def _local_id(unit: object, default: int = -1) -> int:
    """Extract tracker.local_id safely without static attribute coupling."""
    if (tracker := getattr(unit, "tracker", None)) is None:
        return default
    return getattr(tracker, "local_id", default)


def _rich_label(unit: object) -> str:
    """Build colorized `ClassName[local_id]` label."""
    name: str = type(unit).__name__
    local_id: int = _local_id(unit)
    return _c.white(f"{_c.green(name)}[{_c.blue(local_id)}]")
