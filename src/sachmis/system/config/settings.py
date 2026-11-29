from pydantic import Field
from sstcore.system.config import SstSettings

from .defaults import Defaults
from .names import Names


class Settings(SstSettings):
    # NEXT: compare with example in sstcore
    names: Names = Field(default_factory=Names)
    defaults: Defaults = Field(default_factory=Defaults)
