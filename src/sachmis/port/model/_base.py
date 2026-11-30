"""
Model Definition per Company (Provider)

-

"""

__all__: list[str] = [
    "Model",
]


from collections.abc import Mapping
from enum import Enum
from typing import Any

from sstcore.brick.color.box import Colors
from sstcore.port.solid import EnumField, SstEnumMeta

from ._pricing import CostBreakdown, ModelData
from ._provider import Provider

c = Colors()


class Model(Enum, metaclass=SstEnumMeta):
    """Define general properties for models of all providers"""

    data = EnumField[ModelData]()

    def usage_cost(
        self, usage: Mapping[str, Any], *, batch: bool = False
    ) -> CostBreakdown:
        return self.provider.cost_calculator(usage, self.data, batch=batch)

    @property
    def provider(self) -> Provider:
        raise NotImplementedError

    @property
    def api_name(self) -> str:
        return self.data.model_name

    @property
    def context_window(self) -> int:
        return self.data.window

    def __str__(self) -> str:
        """Unique bidirectional identifier for single model"""
        return f"{self.provider.unique}-{self.name.lower()}"

    def __repr__(self) -> str:
        return f"{type(self).__name__}[{self}::{self.name}]"

    def __rich__(self) -> str:  # LATER: improve
        return f"{type(self).__name__}.{c.purple(self.name)}"
