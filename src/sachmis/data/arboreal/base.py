"""
Define the Structure for the Arboreals

-
"""

__all__: list[str] = [
    "ArborealTracker",
    "ArborealRegistry",
    "Arboreal",
]


import time
from collections.abc import Generator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Self
from uuid import UUID

from filelock import FileLock
from loguru import logger
from pydantic import BaseModel, Field, PrivateAttr, ValidationError
from sstcore.brick.field import StrategyField
from sstcore.data.files import BaseModelFiles, SstFile

from ...error import ArboRaiser, ArborealError, DataRaiser
from ...forge.view import iret
from ...port._zero import uid_field


@iret.arbo  # TEST:
class ArborealTracker[ArboT: Arboreal](SstFile):  # LATER: ArboT?
    """Lightweight reference to track and write registry members"""

    arbo_t: str
    unique_id: UUID = uid_field()
    local_id: int = 0  # LATER: field for range protection?

    @classmethod
    def setup(
        cls,
        arbo_t: str,  # CHECK: type? why just the string?
        path: Path,
        unique_id: str | UUID,
        local_id: int,
        *,
        root_dir: Path | None = None,
    ) -> Self:
        tracker: ArborealTracker = cls(
            path=path,
            arbo_t=arbo_t,
            unique_id=unique_id,
            local_id=local_id,
        )
        _check_path = (root_dir / path) if root_dir else path
        if not _check_path.is_file():
            raise ArboRaiser.missing_file(_check_path, arbo=arbo_t)
        return tracker


def _child_name(parent: BaseModel, /):
    args = type(parent).__pydantic_generic_metadata__.get("args")
    return (
        args[0].__name__ if args and isinstance(args[0], type) else "Arboreal"
    )


@iret.arbo  # TEST:
class ArborealRegistry[ArboT: Arboreal](
    BaseModelFiles[ArborealTracker[ArboT], UUID]
):
    """Registry for data of Arboreals"""

    @StrategyField(bind_to_self=True)
    def _item_id(self, item: ArboT, /) -> UUID:
        return item.unique_id

    def _create_local_file(self, path: Path) -> ArborealTracker:
        return ArborealTracker(arbo_t=self.child_name, path=path)

    @property
    def child_name(self) -> str:
        return _child_name(self)

    def by_local_id(self, local_id: int) -> ArborealTracker | None:
        matches: list[ArborealTracker] = self.find(
            lambda t: t.local_id == local_id
        )
        return matches[0] if matches else None

    def local_ids(self) -> set[int]:
        ids: set[int] = {t.local_id for t in self.vault}
        if len(ids) != len(self):
            logger.warning(f"{len(ids)=} but {len(self)=}")
        return ids

    def attach(
        self, arboreal: ArboT, path: Path, local_id: int
    ) -> ArborealTracker:
        return self.register(
            arboreal.sample_tracker(local_id=local_id, path=path)
        )

    def register(self, tracker: ArborealTracker) -> ArborealTracker:
        if existing := self.find(tracker.unique_id):
            raise ArboRaiser.duplicate_member(
                tracker.unique_id,
                parent=self,
                child=self.child_name,
                added_at=existing[0].added_at,
            )
        if not tracker.confirm(self.root_dir):
            raise ArboRaiser.missing_file(tracker.path, arbo=self.child_name)
        self.add(tracker)
        logger.info(f"Attached {tracker} to {self}")
        return tracker


@iret.arbo  # TASK: specify per Arbo
class Arboreal[ArboT: Arboreal](BaseModel):
    """Common attributes of all distributed data objects"""

    tracker: ArborealTracker
    unique_id: UUID = uid_field()
    local_counter: int = 0

    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    last_updated: datetime | None = None

    # Safety toggle: set this or use save_state(lock_required=True)
    _has_lock: bool = PrivateAttr(default=False)

    registry: ArborealRegistry[ArboT] = Field(
        default_factory=ArborealRegistry, init=False, repr=False
    )

    def touch(self) -> datetime:
        self.last_updated: datetime = datetime.now(UTC)
        return self.last_updated

    def sample_tracker(
        self, path: Path, local_id: int = 0, strict=True
    ) -> ArborealTracker:
        """Sample Tracker from Self.Arboreal (not from registry)"""

        if not path.exists():
            if strict:
                raise ArboRaiser.missing_file(path, arbo=self)
            logger.error(f"Tracker sampling with invalid {path=}")

        match (id := self.tracker.local_id, local_id):
            case (0, 0):
                raise DataRaiser.runtime(
                    "Invalid ID: tracked_id = 0 = local_id"
                )
            case (0, _):
                logger.warning(f"Use {local_id=} instead of tracker_{id=}")
                id: int = local_id
            case (_, 0):
                logger.info(f"Using existing tracker_{id=}")
            case (_, _):
                if id == local_id:
                    logger.info(f"Using confirmed_{id=}")
                else:
                    logger.warning(f"Use {local_id=} instead of tracked:{id=}")
                    id: int = local_id

        logger.debug(f"{self}: {self.unique_id}")

        return ArborealTracker.setup(
            arbo_t=type(self).__name__,
            path=path,
            unique_id=self.unique_id,
            local_id=id,
        )

    @classmethod
    def create_with_tracker(cls, path: Path, local_id: int, **kwargs) -> Self:
        """Prefill Tracker before init, update UUID afterwards"""

        logger.info(f"Create {cls.__name__} {local_id}: tracker without uuid")
        tracker: ArborealTracker[Self] = ArborealTracker(
            local_id=local_id,
            path=path,
            unique_id="",
            arbo_t=cls.__name__,
        )
        instance: Self = cls(tracker=tracker, **kwargs)
        instance.tracker.unique_id = instance.unique_id
        instance._ensure_tracker(path)
        logger.info(f"uuid attached: {instance}")

        return instance

    @property
    def child_info(self):
        """Used for Biome and Forest, override for Tree!"""
        return f"{len(self.registry)} {self.child_name}"

    @property
    def child_name(self) -> str:
        return _child_name(self)

    def _next_instance_id(self) -> int:
        self.local_counter += 1
        self.touch()
        logger.debug(
            f"New local id {self.local_counter} created for "
            f"{type(self).__name__}: {self.unique_id}"
        )
        return self.local_counter

    @classmethod
    def read_mode(
        cls,
        file: Path,
        n_retry: int = 3,  # PARAM: -> defaults
        delay: float = 0.1,  # seconds
    ) -> Self:
        """Check for half-written file of other process by pydantic validation"""

        logger.debug(f"Loading {cls.__name__} without lock")
        for attempt in range(n_retry):
            try:
                instance: Self = cls.load_state(file)
                return instance
            except ValidationError as e:
                if e.errors()[0].get("type") == "json_invalid":
                    logger.debug(f"JSON invalid/half-written. {attempt=}.")
                    time.sleep(delay)
                else:
                    logger.error(f"Schema validation failed for {file=}")
                    raise

        raise RuntimeError(f"JSON unreadable (likely corrupted) {file=}")

    @classmethod
    @contextmanager
    def edit_mode(
        cls,
        file: Path,
        save_on_error=False,
        timeout: int = 60,  # seconds PARAM: -> defaults
    ) -> Generator[Self]:
        """Provide the loaded object locked in filesystem while editing"""

        lock_file: Path = file.with_suffix(file.suffix + ".lock")

        with FileLock(lock_file, timeout=timeout):  # TODO: PathGuard.lock
            logger.debug(f"--- Lock acquired for {cls.__name__} ---")

            instance: Self = cls.load_state(file)
            instance._has_lock = True
            try:
                yield instance
                instance.save_state(file)

            finally:
                if save_on_error:  # IDEA: save to backup file?
                    instance.save_state(file)
                instance._has_lock = False
                logger.debug(f"--- Lock released for {cls.__name__} ---")

    @classmethod
    def load_state(cls, file: Path) -> Self:
        logger.info(f"Load {cls.__name__} from json")
        if not file.exists():
            raise ArboRaiser.missing_file(file, arbo=cls.__name__)

        instance: Self = cls.model_validate_json(file.read_text())
        logger.info(f"{cls.__name__} loaded with {instance.child_info}s")

        return instance

    def _ensure_tracker(self, path):
        if self._tracker_adapted(path):
            if self._tracker_adapted(path):
                logger.error("Tracker not ensured after 2 attempts")

    def _tracker_adapted(self, path: Path):
        # LATER: local_id from upper instance??
        tracker: ArborealTracker = self.tracker
        updated = False

        if tracker.arbo_t != (arbo := type(self).__name__):
            logger.error(f"updating {tracker.arbo_t=} for {arbo}")
            tracker.arbo_t = type(self).__name__
            updated = True

        if tracker.unique_id != self.unique_id:
            raise ArboRaiser.uuid_mismatch(
                self.unique_id, tracker.unique_id, arbo=self.child_name
            )

        if tracker.path != path:
            logger.warning(f"updating {tracker.path=} to {path=}")
            tracker.path = path
            updated = True

        return updated

    def save_state(self, file: Path, *, lock_required=True) -> None:
        logger.info(f"Save {(arbo := type(self).__name__)} to json")

        if lock_required and not self._has_lock:
            raise ArborealError(f"FileLock required to write {arbo}!")

        self._ensure_tracker(path=file)
        self.touch()
        file.write_text(self.model_dump_json(indent=2))

        logger.info(f"{arbo} saved with {self.child_info}")
