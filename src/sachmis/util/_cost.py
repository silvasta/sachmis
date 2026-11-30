"""
Calculate the Price out of Token and Usage

-
"""

from collections.abc import Mapping
from decimal import Decimal
from pathlib import Path
from typing import Any

from loguru import logger
from sstcore.util.path import get_project_root

from sachmis.port.model import DummyModel, Gemini, Grok, Provider
from sachmis.port.model._pricing import (
    CostBreakdown,
    CostCalculator,
    ModelData,
)

from ._csv import load_model_data

__all__: list[str] = [
    "PROVIDER_CALCULATORS",
    "calculate_gemini_cost",
    "calculate_xai_cost",
    "load_gemini",
    "load_grok",
    "load_dummy",
]


_CONFIG_DIR: Path = get_project_root() / "configs"

_MILLION = Decimal("1_000_000")


def load_gemini() -> dict[Gemini, ModelData]:
    return load_model_data(Gemini, _CONFIG_DIR / "google.csv")


def load_grok() -> dict[Grok, ModelData]:
    return load_model_data(Grok, _CONFIG_DIR / "xai.csv")


def load_dummy() -> dict[DummyModel, ModelData]:
    """Empty mock data"""
    return {
        m: ModelData(
            model_unique=f"{m}",
            model_name=f"{m.name}-api",
            window=1000,
            price_input=Decimal(0),
            price_output=Decimal(0),
            price_cache=Decimal(0),
            update=None,
            batch_discount=Decimal(0),
        )
        for m in DummyModel
    }


def _compute(
    *,
    uncached_input: int,
    cached: int,
    output: int,
    thinking: int,
    data: ModelData,
    batch: bool,
) -> CostBreakdown:
    mult = data.batch_discount if batch else Decimal("1")
    billable_output = output + thinking

    return CostBreakdown(
        input_tokens=uncached_input,
        cached_tokens=cached,
        output_tokens=output,
        thinking_tokens=thinking,
        input_cost=(uncached_input * data.price_input / _MILLION) * mult,
        cached_cost=(cached * data.price_cache / _MILLION) * mult,
        output_cost=(billable_output * data.price_output / _MILLION) * mult,
    )


def calculate_gemini_cost(
    usage: Mapping[str, Any],
    data: ModelData,
    *,
    batch: bool = False,
) -> CostBreakdown:
    prompt_total = int(usage.get("prompt_token_count") or 0)
    cached = int(usage.get("cached_content_token_count") or 0)
    tool_prompt = int(usage.get("tool_use_prompt_token_count") or 0)
    candidates = int(usage.get("candidates_token_count") or 0)
    thoughts = int(usage.get("thoughts_token_count") or 0)

    uncached_input = max(0, prompt_total - cached) + tool_prompt
    return _compute(
        uncached_input=uncached_input,
        cached=cached,
        output=candidates,
        thinking=thoughts,
        data=data,
        batch=batch,
    )


def calculate_dummy_cost(
    usage: Mapping[str, Any],
    data: ModelData,
    *,
    batch: bool = False,
) -> CostBreakdown:
    return _compute(
        uncached_input=0,
        cached=0,
        output=0,
        thinking=0,
        data=data,
        batch=batch,
    )


def calculate_xai_cost(
    usage: Mapping[str, Any],
    data: ModelData,
    *,
    batch: bool = False,
) -> CostBreakdown:
    known_keys = {
        "totalTokens",
        "promptTokens",
        "promptTextTokens",
        "cachedPromptTextTokens",
        "completionTokens",
        "reasoningTokens",
    }
    if unknown := set(usage) - known_keys:
        logger.warning(
            f"Unknown xAI usage keys (likely server tools): {unknown}"
        )

    prompt_text = int(usage.get("promptTextTokens") or 0)
    cached = int(usage.get("cachedPromptTextTokens") or 0)
    completion = int(usage.get("completionTokens") or 0)
    reasoning = int(usage.get("reasoningTokens") or 0)

    return _compute(
        uncached_input=prompt_text,
        cached=cached,
        output=completion,
        thinking=reasoning,
        data=data,
        batch=batch,
    )


PROVIDER_CALCULATORS: dict[Provider, CostCalculator] = {
    Provider.GOOGLE: calculate_gemini_cost,
    Provider.XAI: calculate_xai_cost,
    Provider.DUMMY: calculate_dummy_cost,
}
