"""
Define the Sachmis Specifications for the SstSystem

-
"""

__all__: list[str] = [
    "SachmisSystem",
    "SachmisConfig",
]


from sstcore.port.system import CliSystem as _CliSystem

# LATER: specify SachmisEmit(ter)??
from sstcore.system.event import Emitter as _Emitter

from .config import SachmisConfig

# CHECK: type ... or not? TypeAliasType or "hard" Type?
type SachmisSystem = _CliSystem[SachmisConfig, _Emitter]
