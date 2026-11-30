"""
Calculate the Price out of Token and Usage

-
"""

__all__: list[str] = [
    "ModelCost",  # LATER: derive per Model
]

from collections.abc import Mapping
from decimal import Decimal
from typing import Any, Unpack

from loguru import logger
from sstcore.port.solid import EnumError

from ..port.model import EvaluatedCost, ModelData, Provider
from ..port.model._data import Eval
from ..port.model._mixin import GrokMixin, GeminiMixin, DummyMixin
from sstcore.port._types import Types as _T  # noqa:N814


_MILLION = Decimal("1_000_000")


class ModelCost(ModelData):
    def evaluate(self, usage: _T.StrMap, **tkw: Unpack[Eval]) -> EvaluatedCost:
        raise NotImplementedError(usage, tkw)

    def calculate(
        self, provider: Provider, usage: _T.StrMap, **tkw: Unpack[Eval]
    ) -> EvaluatedCost:
        match provider:
            case Provider.GOOGLE:
                return GeminiCost.evaluate(usage, **tkw)
            case Provider.XAI:
                return GrokCost.evaluate(usage, **tkw)
            case Provider.DUMMY:
                return DummyCost.evaluate(usage, **tkw)
        raise EnumError(provider, "Failed Dispatch")

    def compute(
        self,
        *,
        uncached_input: int = 0,
        cached: int = 0,
        output: int = 0,
        thinking: int = 0,
        batch: bool = False,
    ) -> EvaluatedCost:
        factor: Decimal = self.batch_discount if batch else Decimal("1")
        out: int = output + thinking
        return EvaluatedCost(
            input_tokens=uncached_input,
            cached_tokens=cached,
            output_tokens=output,
            thinking_tokens=thinking,
            input_cost=(uncached_input * self.price_input / _MILLION) * factor,
            cached_cost=(cached * self.price_cache / _MILLION) * factor,
            output_cost=(out * self.price_output / _MILLION) * factor,
        )


class GeminiCost(ModelCost, GeminiMixin):
    def evaluate(self, usage: _T.StrMap, **tkw: Unpack[Eval]) -> EvaluatedCost:
        prompt_total = int(usage.get("prompt_token_count") or 0)
        cached = int(usage.get("cached_content_token_count") or 0)
        tool_prompt = int(usage.get("tool_use_prompt_token_count") or 0)
        candidates = int(usage.get("candidates_token_count") or 0)
        thoughts = int(usage.get("thoughts_token_count") or 0)

        return self.compute(
            uncached_input=max(0, prompt_total - cached) + tool_prompt,
            cached=cached,
            output=candidates,
            thinking=thoughts,
            batch=tkw.get("batch"),  # WARN: default?
        )


class GrokCost(ModelCost, GrokMixin):
    KNOWN_KEYS: frozenset[str] = frozenset(
        {
            "totalTokens",
            "promptTokens",
            "promptTextTokens",
            "cachedPromptTextTokens",
            "completionTokens",
            "reasoningTokens",
        }
    )

    def evaluate(self, usage: _T.StrMap, **tkw: Unpack[Eval]) -> EvaluatedCost:
        if miss := set(usage) - self.KNOWN_KEYS:
            logger.warning(f"Unknown xAI Usage, (likely server tools): {miss}")
        return self.compute(
            uncached_input=int(usage.get("promptTextTokens") or 0),
            cached=int(usage.get("cachedPromptTextTokens") or 0),
            output=int(usage.get("completionTokens") or 0),
            thinking=int(usage.get("reasoningTokens") or 0),
            batch=tkw.get("batch"),  # WARN: default?
        )


class DummyCost(ModelCost, DummyMixin):
    def evaluate(self, usage: _T.StrMap, **tkw: Unpack[Eval]) -> EvaluatedCost:
        _ = usage
        return self.compute(batch=tkw.get("batch"))
