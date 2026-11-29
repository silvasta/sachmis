"""
Model Definition per Company (Provider)

-

"""

__all__: list[str] = [
    "Provider",
    "ModelBase",
]


from enum import Enum, StrEnum, auto

from sstcore.brick.color.box import Colors
from sstcore.port.solid import BaseEnum, SstEnumMeta

c = Colors()


class Provider(StrEnum):
    XAI = auto()
    GOOGLE = auto()
    #
    DUMMY = auto()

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

    def __str__(self) -> str:
        match self:
            case self.XAI:
                return "xAI"
            case self.GOOGLE:
                return "Google"
            case self.DUMMY:
                return "DummY"

    def __repr__(self) -> str:
        return f"{type(self).__name__}[{self.unique}::{self}]"

    def __rich__(self) -> str:
        """Colorize the words for a perfect Panel Title"""
        match self:  # CHECK: split by _color, __rich__ plus others?
            case self.XAI:
                _c = c.yellow
            case self.GOOGLE:
                _c = c.green
            case self.DUMMY:
                _c = c.purple
        return f"{_c(type(self).__name__)}[{c.a(self.unique)}::{_c(self)}]"


class Model(Enum, metaclass=SstEnumMeta):
    """Define general properties for models of all providers"""

    #  LINE: -- Fill -- -- - -- -- - -- -- - -- -- - -- -- - -- --

    # TODO: Forward-Declared Dependency on Usage!
    # - plus other attributes, forward or regular declared

    @property
    def api_name(self) -> str:
        """Full name that is used for API call"""
        raise NotImplementedError

    @property
    def provider(self) -> Provider:
        """The company behind the Model series"""
        raise NotImplementedError

    #  LINE: -- Properties -- -- - -- -- - -- -- - -- -- - -- -- - -- --

    def __str__(self) -> str:
        """Unique bidirectional identifier for single model"""
        # replace target for Uploader, unique, even more...
        return f"{self.provider.unique}-{self.name.lower()}"

    def __repr__(self) -> str:
        """Unique bidirectional identifier for single model"""
        return f"{type(self).__name__}[{self}::{self.name}]"

    #  LINE: -- TODO -- -- - -- -- - -- -- - -- -- - -- -- - -- --

    @property
    def cli(self) -> str:
        # TASK:  make __rich__ out of this!
        """Colorized for Console output"""
        return f"{type(self).__name__}.{c.purple(self.name)}"
