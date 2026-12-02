from abc import abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, ClassVar

from sstcore import System
from sstcore.brick.color.box import Colors
from sstcore.forge.view import views
from sstcore.port.event.dto import LogDTO, PanelDTO
from sstcore.port.event.emit import LogEmit
from sstcore.port.event.name import EventName
from sstcore.port.represent import CliRenderable

from ...port.event.name import DataEvent
from ...port.model import Provider
from ...system.config import SachmisConfig
from ...util.views import StatusView, StatusViewMixin, UploadViews
from ..files.upload import RemoteState, UploadFile

c: Colors = Colors()


class _FileUploader(  # TEST:
    UploadViews, views.string.SimpleNameMixin, StatusViewMixin
):
    provider: ClassVar[Provider]
    _registry: ClassVar[dict[Provider, type[FileUploader]]] = {}

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        # Only registers concrete branches that bind `provider` (skips intermediate bases)
        if (provider := getattr(cls, "provider", None)) is not None:
            _FileUploader._registry[provider] = cls

    @classmethod
    def for_provider(cls, provider: Provider) -> type[FileUploader]:
        try:
            return cls._registry[provider]
        except KeyError as err:
            raise LookupError(
                f"No FileUploader registered for {provider}"
            ) from err

    # --- Optional override hooks (no ABC enforcement) ---
    def _load_client(self) -> None:
        raise NotImplementedError

    def _fetch_all_files(self) -> list[Any]:
        raise NotImplementedError

    def _to_remote_state(self, online_file: Any) -> RemoteState:
        raise NotImplementedError

    def _upload(self, file: UploadFile) -> RemoteState:
        raise NotImplementedError

    def _remove(self, online_file: Any) -> bool:
        raise NotImplementedError

    def _raw_remote_id(self, online_file: Any) -> str:
        raise NotImplementedError


class FileUploader(UploadViews, views.string.SimpleNameMixin, StatusViewMixin):
    """Public functions for upload and template for remotes"""

    def __init__(self, system: System, local_dir: Path | None = None) -> None:
        self._system: System = system
        self.local_dir: Path = local_dir or self._config.paths.file_dir()
        self.online_files: list[Any] = []  # unvalidated (unknown) files

        self.status: StatusView = StatusView.NEUTRAL
        self.sender: str = type(self).__name__

        self._emit: LogEmit = system.emitter.make(
            DataEvent.UPLOAD_COMPLETED, self.sender
        )
        self._emit_fail: LogEmit = system.emitter.make(
            DataEvent.UPLOAD_FAILED, self.sender
        )
        self._load_client()
        self._log(f"{self}: Client Ready!", level="DEBUG")

    def _log(
        self,
        message: str,
        event: EventName = DataEvent.TRACE,
        level: str = "DEBUG",
        **extra,
    ) -> None:
        self._system.emitter.log(
            event, self.sender, message, level=level, **extra
        )

    def _warn(  # REMOVE:
        self,
        message: str,
        target: Any,
        event: EventName = DataEvent.REMOTE_ORPHAN,
    ):
        """Broadcast an Event that should be immediately visible"""
        self._log(message, event, level="WARNING", target=target)
        self._view(event, target=target)

    def _view(self, event: EventName, target: Any) -> None:
        # REMOVE: replace by new setup
        return self._system.emitter.view(event, self.sender, target)

    @property
    def _config(self) -> SachmisConfig:
        return self._system.config  # ty:ignore

    @property
    @abstractmethod
    def provider(self) -> Provider: ...

    @abstractmethod
    def _load_client(self) -> None:
        """Connect to Remote with API key"""

    @abstractmethod
    def _fetch_all_files(self) -> list[Any]:
        """Load all available files from remote registry"""

    @abstractmethod
    def _to_remote_state(self, online_file: Any) -> RemoteState:
        """Transform raw Online File to Sachmis Remote State with identifier"""

    @abstractmethod
    def _upload(self, file: UploadFile) -> RemoteState:
        """Copy Local File to Remote Registry and collect State"""

    @abstractmethod
    def _remove(self, online_file: Any) -> bool:
        """Remove remote file and confirm success"""

    def get_online_files(self, *, refresh=False) -> list[Any]:
        """Ensure online_files are fetched from remote registry"""
        if refresh or self.online_files is None:
            self.online_files: list[Any] = list(self._fetch_all_files())
            self.status: StatusView = StatusView.PENDING
            self._view(
                event=DataEvent.REMOTE_FETCHED,
                target=_FetchedView(self.provider, len(self.online_files)),
            )
        return self.online_files

    def get_remote_states(self, *, refresh=False) -> list[RemoteState]:
        """Transform all fetched Online Files to project RemoteStates"""
        return [
            self._to_remote_state(online_file)
            for online_file in self.get_online_files(refresh=refresh)
        ]

    def sync_local_file(self, file: UploadFile, *, ensure=False):
        """Check and ensure that file is uploaded"""

        local_ok: bool = file.confirm_local_status(self.local_dir)
        remote_ok: bool = self.confirm_remote_status(file)

        match (local_ok, remote_ok):
            case (True, True):
                self._log(f"online: {file.name}")
            case (True, False):
                self._log(f"uploading: {file.name}")
                self.upload_file(file)
            case (False, True):
                self._warn(  # MOVE: maybe to handler, with filter on EventName
                    message="Orphaned File in Remote Registry!"
                    "Check Pending Model Context before Cleanup!",
                    target=file,
                )
            case (False, False):
                path: Path = self.local_dir / file.local_path
                msg = f"File Missing Online and Local: {path}"
                raise FileNotFoundError(msg, path)  # LATER: better Error

        if ensure and self.confirm_remote_status(file):
            self._emit(message=f"{file.name} confirmed", file=file)
        else:
            raise RuntimeError(f"Failed to ensure: {file.name}", file)

    def confirm_remote_status(self, file: UploadFile) -> bool:
        """Check if RemoteState exists, is valid and in Online Registry"""
        if (remote_state := file.find_remote(self.provider)) is None:
            return False
        remote_matches: list[RemoteState] = [
            online_state
            for online_state in self.get_remote_states()
            if online_state.remote_id == remote_state.remote_id
        ]
        if remote_state.ok and len(remote_matches) == 1:
            return True
        if len(remote_matches) > 1:
            raise RuntimeError("Duplicated Remote Files!", remote_matches)
        self._log(f"drop invalid state: {remote_state}", state=remote_state)
        file.remove_remote(self.provider)
        return False

    def upload_file(self, file: UploadFile) -> UploadFile:
        """Upload 1 file and attach RemoteState to UploadFile"""
        try:
            state: RemoteState = self._upload(file)
            file.attach_remote(state)
            log_dto = LogDTO(
                message=f"uploaded {file.name} → {self.provider}",
                level="SUCCESS",
                extra={"state": state, "file": file},
            )
            self._emit(log=log_dto, target=file)
            return file

        except Exception as err:
            log_dto = LogDTO(
                message=f"upload failed {file.name}: {err}",
                level="ERROR",
                extra={"file": file},
            )
            self._emit_fail(log=log_dto)
            raise

    def show_all_files(self, *, refresh: bool = True) -> list[RemoteState]:
        states: list[RemoteState] = self.get_remote_states(refresh=refresh)
        self._view(
            event=DataEvent.REMOTE_FETCHED,
            target=_RemoteListView(self.provider, states),
        )
        return states

    @abstractmethod
    def _raw_remote_id(self, online_file: Any) -> str:
        """Stable id from SDK object (for delete-not-in-list)."""

    def compare_with_online_files(
        self, local_files: list[UploadFile]
    ) -> CompareResult:
        """
        Split files into: matched | local-only | remote-only

        Identity key = RemoteState.remote_id when present.
        Locals without a state for this target count as local-only.
        """

        remote_states: list[RemoteState] = self.get_remote_states(refresh=True)
        remote_states_by_id: dict[str, RemoteState] = {
            state.remote_id: state for state in remote_states
        }
        matched: list[UploadFile] = []
        local_only: list[UploadFile] = []
        seen_ids: set[str] = set()

        for file in local_files:
            state: RemoteState | None = file.find_remote(target=self.provider)
            if state is None:
                local_only.append(file)
                continue
            seen_ids.add(state.remote_id)

            if state.remote_id in remote_states_by_id and state.ok:
                matched.append(file)
            else:
                local_only.append(file)

        remote_only: list[RemoteState] = [
            state
            for remote_id, state in remote_states_by_id.items()
            if remote_id not in seen_ids
        ]

        result = CompareResult(
            target=self.provider,
            matched=matched,
            local_only=local_only,
            remote_only=remote_only,
        )
        self._view(event=DataEvent.REMOTE_COMPARED, target=result)
        return result

    def delete_all_uploaded_files(self) -> int:
        online_files: list[Any] = self.get_online_files(refresh=True)
        n_online: int = len(online_files)
        n_deleted: int = sum(
            1 for file in online_files if self._remove(online_file=file)
        )
        _view = _DeletedView(self.provider, n_deleted, n_online)
        self._log(message=_view.message, level=_view.level)
        self._view(event=DataEvent.REMOTE_DELETED, target=_view)
        return n_deleted

    def delete_from_list(self, *_args, **_kwargs) -> int:
        """
        Precisely Select and Delete with list of RemoteStates or LocalFiles

        - Avoid killing dangling orphan files to early
          (Model Context Tree with 20 Sprouts dies with the file from node 1)

        - Check first in local CampOperator until global FileManager is ready

        """
        raise NotImplementedError("Wait until progress in local fs management")


@dataclass
class _FetchedView:
    target: str
    count: int

    def __log__(self) -> LogDTO:
        return LogDTO(
            message=f"{self.target}: fetched {self.count}", level="INFO"
        )

    def __cli__(self):

        # TODO: replace by new DtoFactory
        return PanelDTO.from_call(
            text=f"{self.count} remote files",
            title=self.target,
            frame="orange3",
        )


@dataclass
class _DeletedView:
    provider: str
    deleted: int
    total: int

    @property
    def level(self) -> str:
        return "SUCCESS" if self.deleted == self.total else "WARNING"

    @property
    def message(self) -> str:
        return f"{self.provider}: deleted {self.deleted}/{self.total}"

    def __log__(self) -> LogDTO:
        return LogDTO(message=self.message, level=self.level)


@dataclass
class _RemoteListView:
    provider: Provider
    states: list[RemoteState]

    def __log__(self) -> LogDTO:
        return LogDTO(
            message=f"{self.provider}: {len(self.states)} files",
            level="INFO",
            extra={"ids": [s.remote_id for s in self.states]},
        )

    def __cli__(self):

        # TODO: replace by new DtoFactory
        return PanelDTO.from_call(
            text=[str(s) for s in self.states] or ["⟨empty⟩"],
            title=self.provider.__rich__(),
            frame="cyan",
        )


@dataclass
class CompareResult:
    target: Provider
    matched: list[UploadFile] = field(default_factory=list)
    local_only: list[UploadFile] = field(default_factory=list)
    remote_only: list[RemoteState] = field(default_factory=list)

    @property
    def n_total(self) -> int:
        return len(self.matched) + len(self.local_only) + len(self.remote_only)

    def counts(self) -> dict[str, int]:
        return {
            "matched": len(self.matched),
            "local_only": len(self.local_only),
            "remote_only": len(self.remote_only),
            "total": self.n_total,
        }

    def summary_lines(self) -> list[CliRenderable]:
        lines: list[CliRenderable] = [
            f"matched     {len(self.matched)}/{self.n_total}",
            f"local only  {len(self.local_only)}/{self.n_total}",
            f"remote only {len(self.remote_only)}/{self.n_total}",
        ]
        if self.local_only:  # LATER: colors back
            lines.append("— local —")
            lines.extend(self.local_only)
        if self.matched:
            lines.append("— matched —")
            lines.extend(self.matched)
        if self.remote_only:
            lines.append("— remote —")
            lines.extend(self.remote_only)
        return lines

    def __cli__(self):
        # TODO: replace by new DtoFactory
        return PanelDTO.from_call(
            text=self.summary_lines(),
            title=f"{self}",
            frame="cyan",
        )

    def __str__(self):
        return f"{type(self).__name__}[{self.target!r}]"

    def __log__(self) -> LogDTO:
        return LogDTO(
            message=f"{self}",
            level="INFO",
            extra=self.counts(),
        )

    def __rich__(self) -> str:  # TEST:
        c: dict[str, Any] = self.counts()
        return f"{self} ✓{c['matched']} ∆{c['local_only']} ☁{c['remote_only']}"
