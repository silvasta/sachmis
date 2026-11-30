"""
Provide Model Subsets with filtering and presets

-
"""

from loguru import logger

from ..port.model import DummyModel, Gemini, Grok, Model
from ..system.config._defaults import ModelToggle

__all__: list[str] = [
    # "",
]

default_toggle = ModelToggle(dummy=False, grok=True, gemini=True)


def select(dummy=False, grok=False, gemini=False) -> list[Model]:
    """Load combination of all Model Families"""

    return [
        *([dummy for dummy in DummyModel] if dummy else []),
        *([grok for grok in Grok] if grok else []),
        *([gemini for gemini in Gemini] if gemini else []),
    ]


def all() -> list[Model]:  # RENAME:
    """Load combination of all Model Families"""

    return select(dummy=True, grok=True, gemini=True)


def family(toggle: ModelToggle | None = None) -> list[Model]:
    # RENAME:
    """Filter combination of all Model Families by Defaults from json"""

    toggle: ModelToggle = toggle or default_toggle

    if any([toggle.dummy, not toggle.grok, not toggle.gemini]):
        logger.warning(f"ModelToggle away from default values!\n{toggle=}")

    return select(toggle.dummy, toggle.grok, toggle.gemini)


def uniques() -> set[str]:
    return {f"{model}" for model in family()}


def names() -> list[str]:
    return [str(model) for model in family()]


def api_names() -> list[str]:
    return [model.api_name for model in family()]
