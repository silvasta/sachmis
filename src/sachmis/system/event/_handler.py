"""
Setup the Custom Handlers for the SachmisBus

-
"""

from typing import TYPE_CHECKING

from sstcore.port.event import Event, EventHandling
from sstcore.port.system import BusLoader, BusRegistration
from sstcore.system.boot import sst_bus_loader
from sstcore.system.event import (
    CLI_HANDLER,
    LOG_HANDLER,
    TELEMETRY_HANDLER,
    Bus,
    EventHandler,
)

from ...port.event.name import DataEvent


def handling(event: Event) -> None:
    print(f"SACHMIS: {event=}")


if TYPE_CHECKING:
    _x: EventHandling = handling

SachmisHandler = EventHandler(
    call=handling,
    pattern="data.*.*",  # NEXT:
    name="Sachmis",
    fail_loud=True,
)

# Example
LOG_HANDLER.pattern = DataEvent.REGISTRY_SYNC
CLI_HANDLER.pattern = "launch.*.*"

HANDLERS: list[EventHandler] = [
    LOG_HANDLER,
    CLI_HANDLER,
    TELEMETRY_HANDLER,
    SachmisHandler,
]


def bus_registration(bus: Bus) -> None:
    bus.registry.add(HANDLERS)


if TYPE_CHECKING:
    _y: BusRegistration = bus_registration

bus_loader: BusLoader = sst_bus_loader(
    bus_registration,
    use_default_registration=False,
)
