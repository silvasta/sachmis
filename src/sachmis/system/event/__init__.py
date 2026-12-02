"""
Define the Sachmis Events (and Actions?)

-
"""

__all__: list[str] = [
    "bus_loader",
]


from sstcore.port.system import BusLoader
from sstcore.system.boot import sst_bus_loader

from . import _handler


# MOVE: to sachmis.system.__init__?
def bus_loader(
    # LATER: params?
) -> BusLoader:
    """Prepare loader function ready to setup EventBus with SachmisHandlers"""

    return sst_bus_loader(
        _handler.bus_registration,
        use_default_registration=False,
    )
