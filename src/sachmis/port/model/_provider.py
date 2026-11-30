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
from sstcore.port.modulepath import ModulePath
from sstcore.port.solid import EnumError, EnumField, SstEnumMeta

from ._pricing import CostCalculator

c = Colors()


class Provider(Enum, metaclass=SstEnumMeta):
    XAI = auto()
    GOOGLE = auto()
    #
    DUMMY = auto()

    cost_calculator = EnumField[CostCalculator].imports(
        path=ModulePath.parse("sachmis.util._cost:PROVIDER_CALCULATORS"),
        call_it=False,
    )

    @property
    def unique(self) -> str:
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
        return f"{type(self).__name__}[{self.unique}::{self}]"

    @property
    def color(self) -> Painter:
        match self:
            case self.XAI:
                return c.yellow
            case self.GOOGLE:
                return c.green
        return c.purple

    def __rich__(self) -> str:
        """Colorize the words for a perfect Panel Title"""
        _c = self.color
        return f"{_c(type(self).__name__)}[{c(self.unique, 2)}::{_c(self)}]"
