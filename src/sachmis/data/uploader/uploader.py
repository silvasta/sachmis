from itertools import product

from loguru import logger
from sstcore import System
from sstcore.system import Emitter

from ...config.models.family import Provider
from ..files.upload import RemoteState, UploadFile
from .base import CompareResult
from .google import GoogleUploader
from .xai import XaiUploader

type RemoteUploader = XaiUploader | GoogleUploader


def get_uploader_cls(provider: Provider) -> type[RemoteUploader]:
    match provider:
        case Provider.XAI:
            return XaiUploader
        case Provider.GOOGLE:
            return GoogleUploader


def create_uploader(
    system: System, identifier: str | RemoteState
) -> RemoteUploader:

    if isinstance(identifier, str):
        provider = Provider(identifier)
    elif isinstance(identifier, type(RemoteState)):
        provider = Provider(identifier.target)
    else:
        raise ValueError(f"Invalid: {identifier=}, {type(identifier)=}")

    return get_uploader_cls(provider)(system)


class Uploader:
    _uploaders: dict[str, RemoteUploader] = {}

    def __init__(self, system: System, *, xai=False, google=False):
        self.system: System = system
        if xai:
            self.prepare("xai")
        if google:
            self.prepare("google")

    @property
    def clients(self) -> list[RemoteUploader]:
        return list(self._uploaders.values())

    def prepare(self, target: str) -> RemoteUploader:
        """Create Uploader if not cached and provide Instance"""
        if target not in self._uploaders:
            self._uploaders[target] = create_uploader(self.system, target)
            logger.debug(f"Loaded {self._uploaders[target]}")
        return self._uploaders[target]

    def load_files(
        self, files: list[UploadFile], *, ensure: bool = True
    ) -> list[UploadFile]:
        uploaded: list[UploadFile] = []
        em: Emitter = self.system.emitter
        for file, uploader in product(files, self.clients):
            try:
                uploader.sync_local_file(file, ensure=ensure)
                uploaded.append(file)
            except FileNotFoundError:
                em.log(
                    __import__(
                        "sachmis.utils.events", fromlist=["DataEvent"]
                    ).DataEvent.UPLOAD_FAILED,
                    "Uploader",
                    f"missing {file.name}",
                    level="ERROR",
                )
                # AI_QUESTION: for what is this __import__??
            except RuntimeError as err:
                em.log(
                    __import__(
                        "sachmis.utils.events", fromlist=["DataEvent"]
                    ).DataEvent.UPLOAD_FAILED,
                    "Uploader",
                    f"upload failed {file.name}: {err}",
                    level="ERROR",
                )
        return uploaded

    def show_all_files(self) -> None:
        for uploader in self.clients:
            uploader.show_all_files()

    def compare_with_remote_files(
        self, files: list[UploadFile]
    ) -> list[CompareResult]:
        return [
            uploader.compare_with_online_files(files)
            for uploader in self.clients
        ]

    def delete_all_uploaded_files(self) -> None:
        for uploader in self.clients:
            uploader.delete_all_uploaded_files()
