"""
Define the Structure for Emitting

.
"""

from sstcore import System


# CHECK: and remove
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


# CHECK: and remove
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
