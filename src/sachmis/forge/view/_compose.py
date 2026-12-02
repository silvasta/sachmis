"""
Sealed View Injector for Sachmis Presets

- MixInjector: inject a fixed set of domain or sstcore mixins
- No call-site `.plus()` mixing; all mixes live in `_preset.py`

"""

__all__: list[str] = [
    "MixInjector",
    "MixinSlot",
]

from dataclasses import dataclass
from functools import cached_property

from sstcore.forge.compose import MixinBuilder
from sstcore.forge.view import Cli, Log, Repr, Rich, Str
from sstcore.port.empty import ViewSentinel
from sstcore.port.link import portlink
from sstcore.port.shape import Builder
from sstcore.port.solid import MixinCatalog

type MixinSlot = type | MixinCatalog


@portlink(Builder)
@dataclass(frozen=True)
class MixInjector(MixinBuilder):
    """Sealed decorator that injects a fixed dunder mix into a class."""

    cli: MixinSlot = Cli.OFF
    string: MixinSlot = Str.OFF
    rich: MixinSlot = Rich.OFF
    repr: MixinSlot = Repr.OFF
    log: MixinSlot = Log.OFF
    extras: tuple[type, ...] = ()

    @cached_property
    def mixins(self) -> tuple[type, ...]:
        """Resolve active slot mixins in deterministic MRO order."""
        slots: tuple[MixinSlot, ...] = (
            self.cli,
            self.string,
            self.rich,
            self.repr,
            self.log,
        )
        resolved = tuple(
            mixin
            for slot in slots
            if (mixin := _unpack(slot)) is not ViewSentinel
        )
        return resolved + self.extras

    @property
    def _topic_name(self) -> str:
        return "SachmisView"

    def __call__[Cls: type](self, cls: Cls, /) -> Cls:
        """Inject this preset's mixins into `cls`."""
        return self.inject(cls)


def _unpack(slot: MixinSlot) -> type:
    """Resolve a MixinCatalog entry or pass through a raw mixin class."""
    if isinstance(slot, MixinCatalog):
        return slot.mixin
    return slot
