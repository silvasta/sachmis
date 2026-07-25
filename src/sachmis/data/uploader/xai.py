from typing import Any

from xai_sdk import Client

from sachmis.config.models.family import Provider

from ..files.upload import UploadFile, XaiUploadState
from .base import FileUploader


class XaiUploader(FileUploader):
    """Specific operations for xAI Upload"""

    @property
    def provider(self) -> str:
        return Provider.XAI

    def _load_client(self) -> None:
        self.client = Client(api_key=self._config.from_env(key="XAI_API_KEY"))

    def _fetch_all_files(self) -> list[Any]:
        return list(self.client.files.list().data)

    def _raw_remote_id(self, online_file: Any) -> str:
        return online_file.id

    def _upload(self, file: UploadFile) -> XaiUploadState:
        path = str(self.local_dir / file.local_path)
        online_file = self.client.files.upload(path)
        return self._to_remote_state(online_file)

    def _to_remote_state(self, online_file: Any) -> XaiUploadState:
        return XaiUploadState(x_id=online_file.id)

    def _remove(self, online_file: Any) -> bool:
        resp = self.client.files.delete(online_file.id)
        if getattr(resp, "deleted", False):
            self._log(
                f"deleted {online_file.id} ({online_file.filename})",
                level="INFO",
            )
            return True
        self._log(f"delete failed {resp!r}", level="ERROR")
        return False
