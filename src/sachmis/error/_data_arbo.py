"""
Define the Errors for the Data Pipeline

-
"""

__all__: list[str] = [
    "ArborealDataError",
    "ArborealTrackingError",
    "ArboRaiser",
]


from pathlib import Path
from typing import Literal
from uuid import UUID

from sstcore.brick.color.box import Colors
from sstcore.port._error import RaiserField, RaiserMeta, RaiserParams

from ._base import ArborealError

c = Colors()


class ArborealDataError(ArborealError):
    """Control internal State of Biome, Forest and Tree"""

    def __init__(
        self,
        issue: str,
        arbo: str = "Arboreal",
    ):
        super().__init__()
        self.issue: str = issue
        self.arbo: str = arbo


class ArborealTrackingError(ArborealError):
    """Control Global Distributed Location of Biome, Forest and Tree"""

    def __init__(
        self,
        file: Path,
        issue: Literal["Missing", "Exists"],
        arbo: str = "Arboreal",
    ):
        super().__init__(file=str(file), issue=issue, arbo=arbo)
        self.file: Path = file
        self.issue: str = issue
        self.arbo: str = arbo

    def _modify_if_needed(self, rows: list[str]) -> None:
        rows.append(f"{c.g(self.arbo + 'File')}{c.r(self.issue)}")
        rows.append(str(self.file))  # LATER: colorize?


def _arbo_name(arbo: str | type | object) -> str:
    if isinstance(arbo, str):
        return arbo
    if isinstance(arbo, type):
        return arbo.__name__
    return type(arbo).__name__


class ArboRaiser(metaclass=RaiserMeta):
    """Raisers for Biome, Forest, and Tree state and file tracking."""

    _error = ArborealError

    @RaiserField.deco(
        Exception,  # LATER: make other decorator
        "{arbo} state error: {issue}",
        test_input=("Detached branch reference",),
    )
    def state(
        issue: str,  # noqa:N805
        /,
        *,
        arbo: str | type | object = "Arboreal",
    ) -> RaiserParams:
        name: str = _arbo_name(arbo)
        return RaiserParams.create(
            text_kwargs={"arbo": name, "issue": issue},
            error_kwargs={"arbo": name, "issue": issue},
        )

    @RaiserField.deco(
        RuntimeError,
        "FileLock required to write {arbo}",
        test_input=("Tree",),
    )
    def lock_required(
        arbo: str | type | object = "Arboreal",  # noqa: N805
        /,
    ) -> RaiserParams:
        name = _arbo_name(arbo)
        return RaiserParams.create(
            text_kwargs={"arbo": name},
            error_kwargs={"arbo": name, "issue": "lock_required"},
        )

    @RaiserField.deco(
        ValueError,
        "{arbo} UUID mismatch: instance={expected!r} vs tracker={actual!r}",
        test_input=("uuid-a", "uuid-b"),
    )
    def uuid_mismatch(
        expected: UUID | str,  # noqa: N805
        actual: UUID | str,
        /,
        *,
        arbo: str | type | object = "Arboreal",
    ) -> RaiserParams:
        name = _arbo_name(arbo)
        return RaiserParams.create(
            text_kwargs={"arbo": name, "expected": expected, "actual": actual},
            error_kwargs={
                "arbo": name,
                "issue": "uuid_mismatch",
                "expected_uuid": expected,
                "actual_uuid": actual,
            },
        )

    @RaiserField.deco(
        FileNotFoundError,
        "{arbo} file is missing: {file}",
        test_input=(Path("/tmp/forest/tree.json"),),
    )
    def missing_file(
        file: Path,  # noqa: N805
        /,
        *,
        arbo: str | type | object = "Arboreal",
    ) -> RaiserParams:
        name = _arbo_name(arbo)
        return RaiserParams.create(
            text_kwargs={"arbo": name, "file": file},
            error_kwargs={
                "arbo": name,
                "issue": "Missing",
                "file": str(file),  # CHECK: why to str?
            },
        )

    @RaiserField.deco(
        FileExistsError,
        "{arbo} file already exists: {file}",
        test_input=(Path("/tmp/forest/tree.json"),),
    )
    def existing_file(
        file: Path,  # noqa: N805
        /,
        *,
        arbo: str | type | object = "Arboreal",
    ) -> RaiserParams:
        name = _arbo_name(arbo)
        return RaiserParams.create(
            text_kwargs={"arbo": name, "file": file},
            error_kwargs={
                "arbo": name,
                "issue": "Exists",
                "file": str(file),  # CHECK: why to str?
            },
        )

    @RaiserField.deco(
        KeyError,
        "{parent} has no {child} with id {missing_id!r}",
        test_input=("uuid-404",),
    )
    def missing_member(
        missing_id: str,  # noqa: N805
        /,
        *,
        parent: str | type | object = "ArborealRegistry",
        child: str | type | object = "Arboreal",
    ) -> RaiserParams:
        p_name, c_name = _arbo_name(parent), _arbo_name(child)
        return RaiserParams.create(
            text_kwargs={
                "parent": p_name,
                "child": c_name,
                "missing_id": missing_id,
            },
            error_kwargs={
                "parent": p_name,
                "child": c_name,
                "missing_id": missing_id,
            },
        )

    @RaiserField.deco(
        ValueError,
        "{parent} already tracks {child} {duplicate_id!r}",
        test_input=("uuid-dup",),
    )
    def duplicate_member(
        duplicate_id: str | UUID,  # noqa: N805
        /,
        *,
        parent: str | type | object = "ArborealRegistry",
        child: str | type | object = "Arboreal",
        added_at: str = "",
    ) -> RaiserParams:
        p_name, c_name = _arbo_name(parent), _arbo_name(child)
        return RaiserParams.create(
            text_kwargs={
                "parent": p_name,
                "child": c_name,
                "duplicate_id": duplicate_id,
            },
            error_kwargs={
                "parent": p_name,
                "child": c_name,
                "duplicate_id": duplicate_id,
                "added_at": added_at,
            },
        )
