"""
Test for general cost definintion

-
"""

__all__: list[str] = [
    "ModelData",
    "CostCalculating",
    "Eval",
    "EvaluatedCost",
]

from decimal import Decimal
from typing import Protocol, TypedDict
from typing import Unpack as _U  # noqa: N814

from pydantic import BaseModel, ConfigDict, Field
from sstcore.port._types import Types as _T  # noqa:N814

from ._zero import OptionalDate


class ModelData(
    BaseModel, frozen=True, extra="ignore", str_strip_whitespace=True
):
    """
    Validate and Hold Data of Provider Model Parameter

    - all prices in $ per Million Token
    """

    model_unique: str = Field(min_length=1)
    model_name: str = Field(min_length=1)
    context_window: int = Field(gt=0)
    price_input: Decimal = Field(ge=0)
    price_output: Decimal = Field(ge=0)
    price_cache: Decimal = Field(ge=0)
    update: OptionalDate = None
    batch_discount: Decimal = Field(default=Decimal("0.5"), ge=0, le=1)


class CostCalculating(Protocol):
    """Evaluate Usage with Data Table and provide Cost"""

    @property
    def model_name(self) -> str: ...
    @property
    def context_window(self) -> int: ...

    def evaluate(self, usage: _T.StrMap, **tkw: _U[Eval]) -> EvaluatedCost:
        """Compute the Price with the Usage and internal Table"""


class Eval(TypedDict):  # CHECK:
    batch: bool


class EvaluatedCost(BaseModel):
    """Hold Data of 1 calculated Usage"""

    model_config = ConfigDict(frozen=True)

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
