"""
Provider Definition per Company

-
"""

__all__: list[str] = [
    "Provider",
]


from enum import Enum, auto

from sstcore.brick.color.box import Colors
from sstcore.port.color import Painter
from sstcore.port.solid import EnumError, SstEnumMeta

c = Colors()


class Provider(Enum, metaclass=SstEnumMeta):
    XAI = auto()
    GOOGLE = auto()
    DUMMY = auto()

    @property
    def unique(self) -> str:
        # CHECK: def unique(self) -> Literal["x", "g", "d"]:
        """Single identification Char"""
        match self:
            case self.XAI:
                return "x"
            case self.GOOGLE:
                return "g"
            case self.DUMMY:
                return "d"
        raise EnumError(self, "Failed Dispatch")

    def __str__(self) -> str:
        match self:
            case self.XAI:
                return "xAI"
            case self.GOOGLE:
                return "Google"
            case self.DUMMY:
                return "DummY"
        raise EnumError(self, "Failed Dispatch")

    def __repr__(self) -> str:
        return f"{type(self).__name__}::{self}[-{self.unique}]"

    @property
    def color(self) -> Painter:
        match self:
            case self.XAI:
                return c.teal
            case self.GOOGLE:
                return c.green
        return c.yellow

    def __rich__(self) -> str:
        """Colorize the words for a perfect Panel Title"""
        _c = self.color
        return f"{_c(type(self).__name__)}::{_c(self)}[{c(self.unique, 2)}]"
