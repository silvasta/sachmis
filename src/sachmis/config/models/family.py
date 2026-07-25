from abc import ABCMeta, abstractmethod
from enum import Enum, EnumMeta, StrEnum, auto

from sstcore.utils.color import ColorBox

c = ColorBox()


class Provider(StrEnum):  # MOVE: but where?
    XAI = auto()
    GOOGLE = auto()

    def unique_letter(self) -> str:
        match self:
            case self.XAI:
                return "x"
            case self.GOOGLE:
                return "g"

    def __repr__(self) -> str:
        """Display just the name as this Enum will not need any debug log"""
        match self:
            case self.XAI:
                return "xAI"
            case self.GOOGLE:
                return "Google"

    def __rich__(self) -> str:
        """Colorize the words for a perfect Panel Title"""
        start = f"{c.cyan('Remote')}{type(self).__name__}"
        match self:
            case self.XAI:
                return f"{start} {c.yellow(repr(self))}"
            case self.GOOGLE:
                return f"{start} {c.green(repr(self))}"


class AbstractEnum(ABCMeta, EnumMeta):
    """
    This is enough to use ABC in Enum

    Usage:
      class MyABCEnum(Enum, metaclass=AbstractEnum):

    """


class ModelFamily(Enum, metaclass=AbstractEnum):
    """Define general properties for models of all companies"""

    # REFACTOR: Use csv/pyandtic instead of Enum?
    # - still nice with Enum, match and validation
    # - maybe basemodel just for data?

    @property
    def unique(self) -> str:
        """Unique bidirectional identifier for single model"""
        return f"{self.unique_letter}-{self.value}"

    @property
    def id_cli(self) -> str:
        """Colorized for Console output"""
        return f"{c.yellow(self.unique)}-{self.cli}"

    @property
    def cli(self) -> str:
        """Colorized for Console output"""
        return f"{self.family}.{c.magenta(self.name)}"

    @property
    def family(self) -> str:
        """Full name that is used for API call"""
        return self.__class__.__name__

    @property
    @abstractmethod
    def api_name(self) -> str:
        """Full name that is used for API call"""

    @property
    @abstractmethod
    def unique_letter(self) -> str:
        """Unique bidirectional identifier for model company"""

    @property
    @abstractmethod
    def target(self) -> str:
        """Identifier for FileUploader"""
