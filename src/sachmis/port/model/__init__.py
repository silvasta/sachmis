"""
Shape the Enumerated, Configurable and Selectable Model Definitions

-
"""

__all__: list[str] = [
    "Provider",
    "Model",
    "Gemini",
    "Grok",
    "DummyModel",
    # mixin
    # "ModelMixin",
    # "GrokMixin",
    # "GeminiMixin",
    # "DummyMixin",
    # data
    "ModelData",
    "OptionalDate",
    "EvaluatedCost",
    "CostCalculating",
    "Eval",
]

from ._data import (
    CostCalculating,
    Eval,
    EvaluatedCost,
    ModelData,
    OptionalDate,
)

# from ._mixin import DummyMixin, GeminiMixin, GrokMixin, ModelMixin
from ._model import DummyModel, Gemini, Grok, Model
from ._provider import Provider
