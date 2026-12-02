"""
Centralized View Presets for Sachmis Domain Models

- Each preset bundles 1-5 dunders and stays sealed at call sites
- Mixes combine custom Sachmis mixins with sstcore catalog defaults
"""

__all__: list[str] = [
    "SachmisViews",
]

from sstcore.forge.view import Log, Repr, Rich, Str

from ._compose import MixInjector
from ._views import (
    ArboCliMixin,
    ArboLogMixin,
    ArboRichMixin,
    ArboStrMixin,
    ConversationStrMixin,
    PromptCliMixin,
    ResponseCliMixin,
    UsageCliMixin,
)


class SachmisViews:
    """Registry of sealed view decorators for Sachmis models."""

    arbo = MixInjector(
        cli=ArboCliMixin,
        string=ArboStrMixin,
        rich=ArboRichMixin,
        log=ArboLogMixin,
        repr=Repr.OFF,
    )

    conversation = MixInjector(
        cli=ArboCliMixin,
        string=ConversationStrMixin,
        rich=ArboRichMixin,
        log=Log.DATA,
        repr=Repr.OFF,
    )

    prompt = MixInjector(
        cli=PromptCliMixin,
        string=ConversationStrMixin,
        rich=ArboRichMixin,
        log=Log.DATA,
        repr=Repr.OFF,
    )

    response = MixInjector(
        cli=ResponseCliMixin,
        string=ConversationStrMixin,
        rich=ArboRichMixin,
        log=Log.DATA,
        repr=Repr.OFF,
    )

    usage = MixInjector(
        cli=UsageCliMixin,
        string=Str.NAME,
        rich=Rich.SHORT,
        log=Log.DATA,
        repr=Repr.OFF,
    )
