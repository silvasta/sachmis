"""
Test for general cost definintion

-
"""

__all__: list[str] = [
    "ModelData",
    "CostBreakdown",
    "CostCalculator",
]

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Any, Protocol


@dataclass(frozen=True, slots=True)
class ModelData:
    model_unique: str
    model_name: str
    window: int
    price_input: Decimal  # $ / 1M uncached input tokens
    price_output: Decimal  # $ / 1M output + thinking/reasoning tokens
    price_cache: Decimal  # $ / 1M cached input tokens
    update: date | None = None
    batch_discount: Decimal = Decimal("0.5")


@dataclass(frozen=True, slots=True)
class CostBreakdown:
    input_tokens: int
    cached_tokens: int
    output_tokens: int
    thinking_tokens: int
    input_cost: Decimal
    cached_cost: Decimal
    output_cost: Decimal

    @property
    def total_cost(self) -> Decimal:
        return self.input_cost + self.cached_cost + self.output_cost


class CostCalculator(Protocol):
    def __call__(
        self,
        usage: Mapping[str, Any],
        data: ModelData,
        *,
        batch: bool = False,
    ) -> CostBreakdown: ...
