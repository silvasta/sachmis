from sstcore import System
from sstcore.contract.event import EventName


class DataEvent(EventName):
    TRACE = "data.trace"  # LOG # LATER: replace by more precise event
    UPLOAD_COMPLETED = "data.upload.completed"
    UPLOAD_FAILED = "data.upload.failed"
    REMOTE_FETCHED = "data.remote.fetched"
    REMOTE_COMPARED = "data.remote.compared"
    REMOTE_DELETED = "data.remote.deleted"
    REMOTE_ORPHAN = "data.remote.orphan"
    REGISTRY_SYNC = "data.registry.sync"
    # ARBOREAL_SYNC = "data.arboreal.sync"
    # CONVERSATION_NODE = "data.conversation.node"


class TaskEvent(EventName):
    API_CALL = "task.api.call"  # started/finished in payload
    API_RETRY = "task.api.retry"
    API_FAILED = "task.api.failed"
    SPROUT = "task.sprout"  # phase in payload
    CAPSTONE = "task.capstone"


class LaunchEvent(EventName):
    CAMP_READY = "launch.camp.ready"
    CAMP_MISSING = "launch.camp.missing"
    CONFIG_LOADED = "launch.config.loaded"


class _Any:
    def __init__(self, system: System):
        em = system.emitter
        self._log = em.make_log(DataEvent.TRACE, sender=self.sender)  # ty:ignore
        self._view = em.make_view(
            self.sender
        )  # default CliEvent.RENDER# ty:ignore
        self._ok = em.make(DataEvent.UPLOAD_COMPLETED, self.sender)  # ty:ignore
        self._fail = em.make(DataEvent.UPLOAD_FAILED, self.sender)  # ty:ignore

        self._log.info("upload started", path=str(path))  # ty:ignore
        self._ok(path=str(path), bytes=n)  # domain only# ty:ignore
        self._view(panel_dto_or_rich_object)  # cli= and/or log=# ty:ignore
        self._fail(path=str(path), error=str(exc))  # ty:ignore
        self._log.error("upload failed", path=str(path))  # ty:ignore


class DataSync:
    def __init__(self, system: System):
        self.emitter = system.emitter
        self._log = self.emitter.make_log(DataEvent.TRACE, sender="DataSync")
        self._view = self.emitter.make_view(sender="DataSync")
        self._cli = self.emitter.make_cli(sender="DataSync")

    def sync(self):
        self._log.info("Starting sync", count=42)
        # ...
        self._view(some_dto_or_object_with__cli__())
        self._cli.panel("Operation completed", title="Success", frame="green")
