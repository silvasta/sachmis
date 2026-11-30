"""
Define Global Bases for Model Mixins

-
"""

__all__: list[str] = [
    "GrokMixin",
    "GeminiMixin",
    "DummyMixin",
]

from pydantic import BaseModel

from ._provider import Provider


class ModelMixin(BaseModel, frozen=True):
    # TODO: create parallel frozen/not frozen branch
    provider: Provider


class GrokMixin(ModelMixin):
    provider: Provider = Provider.XAI


class GeminiMixin(ModelMixin):
    provider: Provider = Provider.GOOGLE


class DummyMixin(ModelMixin):
    provider: Provider = Provider.DUMMY
