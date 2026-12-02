"""
Centralized Domain Views for Sachmis

Examples:
    @iret.arbo
    class Arboreal(BaseModel): ...

    @iret.prompt
    class Prompt(Conversation): ...

    @iret.response
    class Response(Conversation): ...
"""

__all__: list[str] = [
    "iret",
    "MixInjector",
    "SachmisViews",
]

from ._compose import MixInjector
from ._preset import SachmisViews

iret = SachmisViews()
