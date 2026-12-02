"""
Setup the Custom Handlers for the SachmisBus

-
"""

__all__: list[str] = [
    "SachmisHandler",
    "HANDLERS",
    "bus_registration",
]

from typing import TYPE_CHECKING

from sstcore.port.event import BusRegistration, Event, EventBus, EventHandling
from sstcore.system.event import (
    CLI_HANDLER,
    LOG_HANDLER,
    TELEMETRY_HANDLER,
    Bus,
    EventHandler,
)

from ...port.event.name import DataEvent


def _handling(event: Event) -> None:
    print(f"SACHMIS: {event=}")


if TYPE_CHECKING:
    _x: EventHandling = _handling

SachmisHandler = EventHandler(
    call=_handling,
    pattern="data.*.*",  # NEXT:
    name="Sachmis",
    fail_loud=True,
)

# Example
LOG_HANDLER.pattern = DataEvent.REGISTRY_SYNC
# TASK: proper EventNames and matching!
CLI_HANDLER.pattern = "launch.*.*"

HANDLERS: list[EventHandler] = [
    LOG_HANDLER,
    CLI_HANDLER,
    TELEMETRY_HANDLER,
    SachmisHandler,
]


def bus_registration(bus: Bus) -> None:
    # FIX:
    bus.registry.add(HANDLERS)


def _bus_registration(bus: EventBus) -> None:
    # FIX:
    bus.registry.add(HANDLERS)


if TYPE_CHECKING:
    _y: BusRegistration = bus_registration
    _z: BusRegistration = _bus_registration
