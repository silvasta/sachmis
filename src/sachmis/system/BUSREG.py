from sstcore.contract.event import Event
from sstcore.system import EventBus, EventHandler

from .event1 import DataEvent


def on_upload_metrics(event: Event): ...
def on_orphan(event: Event): ...


def register_sachmis_handlers(bus: EventBus) -> None:
    bus.subscribe(
        "data.upload.*", EventHandler("upload-metrics", on_upload_metrics)
    )
    bus.subscribe(
        DataEvent.REMOTE_ORPHAN,
        EventHandler("orphan-highlight", on_orphan, fail_loud=False),
    )
