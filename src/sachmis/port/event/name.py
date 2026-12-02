"""
Define the Bus Identification

.
"""

from sstcore.port.event.name import EventName


class DataEvent(EventName):
    TRACE = "data.trace"  # LOG # LATER: replace by more precise event
    UPLOAD_COMPLETED = "data.upload.completed"
    UPLOAD_FAILED = "data.upload.failed"
    REMOTE_FETCHED = "data.remote.fetched"
    REMOTE_COMPARED = "data.remote.compared"
    REMOTE_DELETED = "data.remote.deleted"
    REMOTE_ORPHAN = "data.remote.orphan"
    REGISTRY_SYNC = "data.registry.sync"
    ORCHESTRATE = "data.orchestrate.ready"
    # ARBOREAL_SYNC = "data.arboreal.sync"
    # CONVERSATION_NODE = "data.conversation.node"


class TaskEvent(EventName):
    API_CALL = "task.api.call"  # started/finished in payload
    API_RETRY = "task.api.retry"
    API_FAILED = "task.api.failed"
    SPROUT = "task.sprout"  # phase in payload
    CAPSTONE = "task.capstone"
    PROCESS = "task.response.process"
    EXTRACT = "task.dag.extract"


class LaunchEvent(EventName):
    CAMP_READY = "launch.camp.ready"
    CAP_READY = "launch.capstone.ready"
    CAMP_MISSING = "launch.camp.missing"
    CONFIG_LOADED = "launch.config.loaded"
