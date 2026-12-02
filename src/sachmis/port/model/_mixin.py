"""
Define Global Bases for Model Mixins

-
"""

__all__: list[str] = [
    "ModelMixin",
    "GrokMixin",
    "GeminiMixin",
    "DummyMixin",
    "FrozenMixin",
]

from typing import ClassVar

from pydantic import BaseModel

from ._model import DummyModel, Gemini, Grok, Model
from ._provider import Provider


class FrozenMixin(BaseModel, frozen=True): ...


# TASK: check non-BaseModel!!!


class ModelMixin(BaseModel, frozen=True):
    provider: Provider = Provider.DUMMY
    model_enum: ClassVar[type[Model]]


class GrokMixin(ModelMixin):
    provider: Provider = Provider.XAI
    model_enum: ClassVar[type[Model]] = Grok


class GeminiMixin(ModelMixin):
    provider: Provider = Provider.GOOGLE
    model_enum: ClassVar[type[Model]] = Gemini


class DummyMixin(ModelMixin):
    provider: Provider = Provider.DUMMY
    model_enum: ClassVar[type[Model]] = DummyModel
