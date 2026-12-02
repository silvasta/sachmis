"""
Define the Errors for the Data Pipeline

-
"""

__all__: list[str] = [
    "CapstoneError",
    "SproutError",
    "TaskRaiser",
]


from sstcore.port.raising import RaiserField, RaiserMeta

from ._base import SachmisTaskError


class CapstoneError(SachmisTaskError):
    """Observe the Main Routing Point of the Project"""


class SproutError(SachmisTaskError):
    """Track Position of Global Data Connector"""


class TaskRaiser(metaclass=RaiserMeta):
    """Raisers for task routing and Sprout coordination."""

    _error = SachmisTaskError

    capstone = RaiserField[[str]](
        RuntimeError,
        "Capstone routing failed: {detail}",
        test_input=("No active route registered for task",),
        sst_error=CapstoneError,
    )
    sprout = RaiserField[[str]](
        RuntimeError,
        "Sprout connector failed: {detail}",
        test_input=("Sprout handle closed before commit",),
        sst_error=SproutError,
    )
