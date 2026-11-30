"""
Assemble the Settings

.
"""

__all__: list[str] = [
    "Settings",
]


from pydantic import Field
from sstcore.system.config import SstSettings

from ._defaults import Defaults
from ._names import Names


class Settings(SstSettings):
    # CHECK:
    # names: Names = Field(default_factory=Names)
    # defaults: Defaults = Field(default_factory=Defaults)
    names = Field(default_factory=Names)
    defaults = Field(default_factory=Defaults)
