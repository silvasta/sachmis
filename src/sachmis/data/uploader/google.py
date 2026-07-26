import time
from typing import Any

from google.genai import Client

from ...config.models.family import Provider
from ..files.upload import GoogleUploadState, UploadFile
from .base import FileUploader


class GoogleUploader(FileUploader):
    """Specific operations for Google Upload"""

    @property
    def provider(self) -> str:
        return Provider.GOOGLE

    def _load_client(self) -> None:
        self.client = Client(
            api_key=self._config.from_env(key="GEMINI_API_KEY")
        )

    def _fetch_all_files(self) -> list[Any]:
        """Load all available files from remote registry"""
        return list(self.client.files.list())

    def _raw_remote_id(self, online_file: Any) -> str:
        return online_file.uri

    def _upload(self, file: UploadFile) -> GoogleUploadState:
        """Upload 1 file and attach remote state to UploadFile"""

        path = str(self.local_dir / file.local_path)

        if path.endswith((".tex", ".latex")):
            mime_type = "text/plain"
        # LATER: better handling of different files,
        # what was this magic ending detector?
        else:
            mime_type = None

        online: Any = self.client.files.upload(
            file=path, config={"mime_type": mime_type}
        )

        while getattr(online, "state", None) == "PROCESSING":
            self._log(f"waiting for Google process {file.name}")
            time.sleep(1)
            online = self.client.files.get(name=str(online.name))

        if getattr(online, "state", None) == "FAILED":
            raise ValueError(f"Google processing failed: {file.name}")

        return self._to_remote_state(online)

    def _to_remote_state(self, online_file: Any) -> GoogleUploadState:
        return GoogleUploadState(
            g_uri=online_file.uri,
            g_mime_type=online_file.mime_type,
            g_name=online_file.name,
        )

    def _remove(self, online_file: Any) -> bool:
        try:
            self.client.files.delete(name=online_file.name)
            self._log(f"deleted {online_file.name}", level="INFO")
            return True
        except Exception as error:
            self._log(
                f"delete failed {online_file.name}: {error}", level="ERROR"
            )
            return False
