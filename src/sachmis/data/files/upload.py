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
from sstcore.brick.color.box import Colors
from sstcore.data.files import SstFile, SstFiles

from ...port._zero import utc_field
from ...port.model import Provider
from ...util.views import StatusView

c = Colors()

type RemoteState = Annotated[
    XaiUploadState | GoogleUploadState, Field(discriminator="unique")
]


class UploadState(BaseModel):
    last_upload: datetime = utc_field()
    unique: str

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
        return f"{c.azure(self.unique)}:{c(self.remote_id, self.status.color)}"

    def __str__(self) -> str:
        return f"{self.unique!r}:{self.remote_id}"


class XaiUploadState(UploadState):
    unique: str = Provider.XAI.unique
    x_id: str

    # # LATER: @property
    # def ok(self) -> bool | None: return ???

    @property
    def remote_id(self) -> str:
        return self.x_id


class GoogleUploadState(UploadState):
    unique: str = Provider.GOOGLE.unique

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
        self.remote_states[state.unique] = state
        self.touch()

    def find_remote(self, unique: str | Provider) -> RemoteState | None:
        return self.remote_states.get(unique)

    def has_remote(self, unique: str | Provider) -> bool:
        return unique in self.remote_states

    def remove_remote(self, unique: str | Provider) -> RemoteState | None:
        if remote_state := self.remote_states.pop(unique, None):
            self.touch()
        return remote_state


class UploadRegistry(SstFiles[UploadFile]):
    """Registry specifically for UploadFiles"""

    def _create_local_file(self, local_path: Path, /) -> UploadFile:
        return UploadFile(path=local_path)
