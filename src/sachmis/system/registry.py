from sstcore.system import EventBus, EventHandler

from .event import DataEvent

# AI: first sketch, location `sachmis.systems.register` fine?


def register_sachmis_handlers(bus: EventBus) -> None:
    bus.subscribe(
        "data.upload.*", EventHandler("upload-metrics", on_upload_metrics)
    )
    bus.subscribe(
        DataEvent.REMOTE_ORPHAN,
        EventHandler("orphan-highlight", on_orphan, fail_loud=False),
    )
    # API failures → richer panel already via __cli__ on exception path; event is optional
