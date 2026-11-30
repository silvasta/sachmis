"""
Define the Errors for the Data Pipeline

-
"""

__all__: list[str] = [
    "NotInCampError",
    "LaunchRaiser",
]


from pathlib import Path

from sstcore.port._error import RaiserField, RaiserMeta, RaiserParams

from ._base import SachmisLaunchError


class NotInCampError(SachmisLaunchError, FileNotFoundError):
    """Launch requires CWD inside an IretCamp with Forest and Base."""


class LaunchRaiser(metaclass=RaiserMeta):
    """Raisers for pre-execution and workspace checks."""

    _error = SachmisLaunchError

    @RaiserField.deco(
        Exception,
        (
            "Current location not in {location}!\n"
            "Create new Base with Forest: sachmis init {{-n NAME}}\n"
            "Find existing Bases with: sachmis show bases"
        ),
        test_input=(),
        sst_error=NotInCampError,
    )
    def not_in_camp(
        cwd: Path | None = None,  # noqa: N805
        /,
        *,
        location: str = "Camp of Forest and Base",
    ) -> RaiserParams:
        error_kw: dict[str, object] = {"location": location}
        if cwd is not None:
            error_kw["cwd"] = str(cwd)
        return RaiserParams.create(
            text_kwargs={"location": location},
            error_kwargs=error_kw,
        )
