"""
Identify unexpected problems and pinpoint what happened

Consider:
 - Data
 - Setup and Launch
 - Task

"""

__all__: list[str] = [
    "SachmisError",
    # Data
    "SachmisDataError",
    "DataOperationError",
    "ConversationError",
    "PromptError",
    "ResponseError",
    "TreeGraphError",
    "ArborealError",
    "ArborealDataError",
    "ArborealTrackingError",
    ##
    "DataRaiser",
    "GraphRaiser",
    "ConversationRaiser",
    "ArboRaiser",
    # Task
    "SachmisTaskError",
    "CapstoneError",
    "SproutError",
    "ApiCallError",
    "DummiError",
    "GeminiError",
    "GrokError",
    ##
    "TaskRaiser",
    "ApiRaiser",
    # Launch
    "SachmisLaunchError",
    "NotInCampError",
    ##
    "LaunchRaiser",
]
from ._base import (
    ApiCallError,
    ArborealError,
    ConversationError,
    DataOperationError,
    SachmisDataError,
    SachmisError,
    SachmisLaunchError,
    SachmisTaskError,
)
from ._data import DataRaiser
from ._data_arbo import ArboRaiser, ArborealDataError, ArborealTrackingError
from ._data_chat import (
    ConversationRaiser,
    GraphRaiser,
    PromptError,
    ResponseError,
    TreeGraphError,
)
from ._launch import LaunchRaiser, NotInCampError
from ._task import CapstoneError, SproutError, TaskRaiser
from ._task_api import ApiRaiser, DummiError, GeminiError, GrokError
