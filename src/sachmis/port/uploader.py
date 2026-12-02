from typing import Any, Protocol

from .model import Provider


class ProviderScoped(Protocol):  # REMOVE:
    """Satisfied by both ClassVar[Provider] on services and fields on BaseModels."""

    @property
    def provider(self) -> Provider: ...


class FileSyncing(ProviderScoped, Protocol):  # CHECK:
    """Decoupled uploader contract exposed by port."""

    def sync_local_file(self, file: Any, *, ensure: bool = False) -> None: ...
    def upload_file(self, file: Any) -> Any: ...
    def get_remote_states(self, *, refresh: bool = False) -> list[Any]: ...
    def compare_with_online_files(self, local_files: list[Any]) -> Any: ...
    def delete_all_uploaded_files(self) -> int: ...
