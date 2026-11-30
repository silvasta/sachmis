"""
Calculate the Price out of Token and Usage

-
"""

__all__: list[str] = [
    "ModelCost",  # LATER: derive per Model
]

from collections.abc import Mapping
from decimal import Decimal
from typing import Any

from loguru import logger
from sstcore.port.solid import EnumError

from ..port.model import EvaluatedCost, ModelData, Provider


class ModelCost(ModelData):
    def calculate(
        self,
        provider: Provider,
        usage: Mapping[str, Any],
        *,
        batch: bool = False,
    ) -> EvaluatedCost:
        match provider:
            case Provider.GOOGLE:
                return self.from_gemini(usage, batch=batch)
            case Provider.XAI:
                return self.from_xai(usage, batch=batch)
            case Provider.DUMMY:
                return self.from_dummy(usage, batch=batch)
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
        mult: Decimal = self.batch_discount if batch else Decimal("1")
        out: int = output + thinking
        return EvaluatedCost(
            input_tokens=uncached_input,
            cached_tokens=cached,
            output_tokens=output,
            thinking_tokens=thinking,
            input_cost=(uncached_input * self.price_input / _MILLION) * mult,
            cached_cost=(cached * self.price_cache / _MILLION) * mult,
            output_cost=(out * self.price_output / _MILLION) * mult,
        )

    def from_gemini(
        self,
        usage: Mapping[str, Any],
        *,
        batch: bool = False,
    ) -> EvaluatedCost:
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
            batch=batch,
        )

    def from_xai(
        self,
        usage: Mapping[str, Any],
        *,
        batch: bool = False,
    ) -> EvaluatedCost:
        if unknown := set(usage) - _XAI_KNOWN_KEYS:
            logger.warning(
                f"Unknown xAI usage keys (likely server tools): {unknown}"
            )
        return self.compute(
            uncached_input=int(usage.get("promptTextTokens") or 0),
            cached=int(usage.get("cachedPromptTextTokens") or 0),
            output=int(usage.get("completionTokens") or 0),
            thinking=int(usage.get("reasoningTokens") or 0),
            batch=batch,
        )

    def from_dummy(
        self,
        usage: Mapping[str, Any],
        *,
        batch: bool = False,
    ) -> EvaluatedCost:
        _ = usage
        return self.compute(batch=batch)


_XAI_KNOWN_KEYS = frozenset(
    {
        "totalTokens",
        "promptTokens",
        "promptTextTokens",
        "cachedPromptTextTokens",
        "completionTokens",
        "reasoningTokens",
    }
)
_MILLION = Decimal("1_000_000")
