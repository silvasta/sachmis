"""
Calculate the Price out of Token and Usage

-
"""

__all__: list[str] = [
    "ModelCost",
    "GrokCost",
    "GeminiCost",
    "DummyCost",
]

from decimal import Decimal
from typing import Unpack as _U  # noqa: N814

from loguru import logger
from sstcore.port._types import Types as _T  # noqa:N814

from ...forge.view import iret
from ...port import _mixin
from ...port import model as _pm
from ...port.model import Eval

MILLION = Decimal("1_000_000")


@iret.usage  # TASK: derive this from EvaluatedCost to view Usage
class ModelCost(_pm.ModelData, _mixin.ModelMixin):
    """Evolve ModelData to an operating Tool"""

    def evaluate(self, usage: _T.StrMap, **tkw: _U[Eval]) -> _pm.EvaluatedCost:
        """Prepare for Models"""
        raise NotImplementedError(usage, tkw)

    def compute(
        self,
        *,
        uncached_input: int = 0,
        cached: int = 0,
        output: int = 0,
        thinking: int = 0,
        batch: bool = False,
    ) -> _pm.EvaluatedCost:
        factor: Decimal = self.batch_discount if batch else Decimal("1")
        out: int = output + thinking
        return _pm.EvaluatedCost(
            input_tokens=uncached_input,
            cached_tokens=cached,
            output_tokens=output,
            thinking_tokens=thinking,
            input_cost=(uncached_input * self.price_input / MILLION) * factor,
            cached_cost=(cached * self.price_cache / MILLION) * factor,
            output_cost=(out * self.price_output / MILLION) * factor,
        )


class GeminiCost(ModelCost, _mixin.GeminiMixin):
    def evaluate(self, usage: _T.StrMap, **tkw: _U[Eval]) -> _pm.EvaluatedCost:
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


class GrokCost(ModelCost, _mixin.GrokMixin):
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

    def evaluate(self, usage: _T.StrMap, **tkw: _U[Eval]) -> _pm.EvaluatedCost:
        if miss := set(usage) - self.KNOWN_KEYS:
            logger.warning(f"Unknown xAI Usage, (likely server tools): {miss}")
        return self.compute(
            uncached_input=int(usage.get("promptTextTokens") or 0),
            cached=int(usage.get("cachedPromptTextTokens") or 0),
            output=int(usage.get("completionTokens") or 0),
            thinking=int(usage.get("reasoningTokens") or 0),
            batch=tkw.get("batch"),  # WARN: default?
        )


class DummyCost(ModelCost, _mixin.DummyMixin):
    def evaluate(self, usage: _T.StrMap, **tkw: _U[Eval]) -> _pm.EvaluatedCost:
        _ = usage
        return self.compute(batch=tkw.get("batch"))
