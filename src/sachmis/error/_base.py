"""
Define the Structure of the Sachmis Exceptions

-
"""

__all__: list[str] = [
    "SachmisError",
    # Data
    "SachmisDataError",
    "DataOperationError",
    "ConversationError",
    "ArborealError",
    # Task
    "SachmisTaskError",
    "ApiCallError",
    # Launch
    "SachmisLaunchError",
]


from sstcore.error import SstCoreError


class SachmisError(SstCoreError):
    """Root of all Custom Project Errors"""


### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --
### DataError
### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --


class SachmisDataError(SachmisError):
    """Root of all Data Level Errors"""


### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --


class DataOperationError(SachmisDataError):
    """Track Data from FileSystem trough Pipeline and Back"""


class ArborealError(SachmisDataError):
    """Observe interaction of Arboreals and Distributed Files"""


class ConversationError(SachmisDataError):
    """Observe interaction of Promp, Response, and Graph"""


### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --
### TaskError
### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --


class SachmisTaskError(SachmisError):
    """Observe Status of Task Execution"""


### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --


class ApiCallError(SachmisTaskError):
    """Gather all information, ID, Time, Retry..."""


### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --
### LaunchError (maybe SettingError,Setuperror)
### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --


class SachmisLaunchError(SachmisError):
    """Observe Problems that happens before and around Execution"""
