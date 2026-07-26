from enum import Enum, auto

from rich.console import RenderableType
from sstcore.contract.cli import PanelDTO
from sstcore.contract.external import RichProtocol
from sstcore.contract.log import LogDTO
from sstcore.utils import ColorBox

c = ColorBox()


class StatusView(Enum):
    """Create Dynamic Views adaptive to the progress"""

    GOOD = auto()
    PENDING = auto()
    BAD = auto()
    NEUTRAL = auto()

    # LATER: define if for Files, States, Uploader or something elsse
    @property
    def color(self) -> str:  # LATER: return color from palette
        match self:
            case self.GOOD:
                return "green"
            case self.PENDING:
                return "orange3"
            case self.BAD:
                return "red"
            case self.NEUTRAL:
                return "cyan"

    @classmethod
    def from_bool(cls, x: bool, y: bool) -> StatusView:
        # LATER: find some senseful logic
        match (x, y):
            case (True, True):
                return cls.GOOD
            case (True, False) | (False, True):
                return cls.PENDING
            case (False, False):
                return cls.BAD
            case (_, _):
                return cls.NEUTRAL


class StatusViewMixin:
    status: StatusView = StatusView.NEUTRAL

    # TODO: self.status.color = color of CliDTO
    def __rich__(self) -> str:
        return c(str(self), self.status.color)


class UploadViews:
    remote_files = []

    def __cli__(self):
        title: RenderableType = (
            self.__rich__() if isinstance(self, RichProtocol) else str(self)
        )
        PanelDTO.from_call(
            target=self.remote_files,
            title=title,
        )

    def __log__(self):
        return LogDTO(
            message=f"{self}[{len(self.remote_files)}]",
            level="INFO",
            metrics={"files": self.remote_files},
        )

    def __repr__(self) -> str:
        return f"{self}[{self.remote_files}]"
