"""
Define the Errors for the Data Pipeline

-
"""

__all__: list[str] = [
    "DataRaiser",
]


from pathlib import Path

from sstcore.brick.color.box import Colors
from sstcore.port._error import RaiserField, RaiserMeta

from ._base import DataOperationError

#  LINE: -- Transfer and Operation -- -- - -- -- - -- -- - -- -- - -- -- - -- --


c = Colors()


class DataRaiser(metaclass=RaiserMeta):
    """Raisers for filesystem and pipeline data operations"""

    _error = DataOperationError

    runtime = RaiserField[[str]](
        RuntimeError,
        "{detail}",
        test_input=("Required data not available within this setup.",),
    )
    io = RaiserField[[Path, str]](
        OSError,
        "Filesystem error at {path}: {detail}",
        test_input=(Path("/tmp/camp/oasis.json"), "file not readable"),
    )
