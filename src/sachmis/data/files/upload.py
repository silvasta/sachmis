"""
Handle Local Files (pdf,code,any..) for Upload

- (Upload->Remote)State: Collect and apply Identifier at Upload or Usage

- UploadFile: Track local file and remote state over time

"""

__all__: list[str] = [
    "UploadState",
    "XaiUploadState",
    "GoogleUploadState",
    "RemoteState",
    "UploadFile",
    "UploadRegistry",
]

from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Annotated

from pydantic import BaseModel, Field
from sstcore.data import FileRegistry, SstFile
from sstcore.utils import ColorBox
from sstcore.utils.view.mixin.log import PydanticDataMixin
from sstcore.utils.view.mixin.string import SimpleNameMixin

from ...config.models.family import Provider
from ...utils.views import StatusView

c = ColorBox()

type RemoteState = Annotated[
    XaiUploadState | GoogleUploadState, Field(discriminator="target")
]


class UploadState(SimpleNameMixin, PydanticDataMixin, BaseModel):
    last_upload: datetime = Field(default_factory=lambda: datetime.now(UTC))
    target: Provider

    @property
    def age(self) -> timedelta:
        """Return time since last upload of file"""
        return datetime.now(UTC) - self.last_upload

    @property
    def ok(self) -> bool | None:
        return None

    @property
    def remote_id(self) -> str:
        raise NotImplementedError

    @property
    def status(self) -> StatusView:
        return (
            StatusView.PENDING
            if self.ok is None
            else StatusView.GOOD
            if self.ok
            else StatusView.BAD
        )

    def __rich__(self) -> str:
        return f"{c.cyan(self.target)}:{c(self.remote_id, self.status.color)}"

    def __str__(self) -> str:
        return f"{self.target!r}:{self.remote_id}"


class XaiUploadState(UploadState):
    target: Provider = Provider.XAI
    x_id: str

    # # LATER: @property
    # def ok(self) -> bool | None: return ???

    @property
    def remote_id(self) -> str:
        return self.x_id


class GoogleUploadState(UploadState):
    target: Provider = Provider.GOOGLE

    g_uri: str
    g_mime_type: str
    g_name: str

    @property
    def is_outdated(self) -> bool:
        """Files are deleted after 48 hours"""
        return self.age > timedelta(hours=47)  # PARAM:

    @property
    def ok(self) -> bool:
        return not self.is_outdated

    @property
    def remote_id(self) -> str:
        return self.g_uri  # TEST:


class UploadFile(SstFile):
    remote_states: dict[str, RemoteState] = Field(default_factory=dict)

    def attach_remote(self, state: RemoteState):
        self.remote_states[state.target] = state
        self.touch()

    def find_remote(self, target: str | Provider) -> RemoteState | None:
        return self.remote_states.get(target)

    def has_remote(self, target: str | Provider) -> bool:
        return target in self.remote_states

    def remove_remote(self, target: str | Provider) -> RemoteState | None:
        if remote_state := self.remote_states.pop(target, None):
            self.touch()
        return remote_state

    def __rich__(self):
        """Printer.ColorMixin will colorize the Path"""
        return self.local_path


class UploadRegistry(FileRegistry[UploadFile]):
    """Registry specifically for UploadFiles"""

    def _create_local_file(self, local_path: Path) -> UploadFile:
        return UploadFile(local_path=local_path)  # FIX: slug
