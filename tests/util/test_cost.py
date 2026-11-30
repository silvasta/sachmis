# tests/test_model_pricing.py
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
from sstcore.port.solid import EnumFieldMap

from sachmis.port.model import Gemini, Grok, Model
from sachmis.util.cost import ModelTable

# ---------------------------------------------------------------------------
# 1. EnumField hydration & CSV coverage
# ---------------------------------------------------------------------------


def test_validate_all_enum_fields() -> None:
    """Every Enum member across Gemini, Grok, and Provider must resolve."""
    EnumFieldMap.validate_all(strict=True)


@pytest.mark.parametrize("enum_cls", [Gemini, Grok])
def test_all_models_expose_csv_metadata(enum_cls: type[Model]) -> None:
    EnumFieldMap.for_enum(enum_cls).validate(strict=True)

    for model in enum_cls:
        assert model.api_name
        assert model.context_window > 0
        assert model.data.model_unique == model.value
        assert model.data.price_input >= Decimal("0")
        assert model.data.price_output >= Decimal("0")
        assert model.data.price_cache >= Decimal("0")


def test_gemini_g38_metadata() -> None:
    assert Gemini.G38.api_name == "gemini-3.8-flash"
    assert Gemini.G38.context_window == 1_000_000
    assert Gemini.G38.data.update == date(2027, 1, 1)


def test_grok_g45_metadata() -> None:
    assert Grok.G45.api_name == "grok-4.5"
    assert Grok.G45.context_window == 500_000
    assert Grok.G45.data.update is None


# ---------------------------------------------------------------------------
# 2. CSV schema validation edge cases
# ---------------------------------------------------------------------------


def test_csv_strips_header_whitespace_and_parses_dates(tmp_path: Path) -> None:
    csv_file = tmp_path / "valid.csv"
    csv_file.write_text(
        "model_unique, model_name, context_window, price_input, price_output,"
        " price_cache, update\n"
        "m1, test-model, 128000, 1.5, 6.0, 0.15, 01.01.2027\n"
        "m2, test-model-2, 64000, 0.5, 2.0, 0.05,\n",
        encoding="utf-8-sig",
    )

    table = ModelTable.from_csv(csv_file)
    assert len(table.rows) == 2
    assert table.rows[0].update == date(2027, 1, 1)
    assert table.rows[1].update is None


def test_csv_rejects_duplicate_model_unique(tmp_path: Path) -> None:
    csv_file = tmp_path / "dupes.csv"
    csv_file.write_text(
        "model_unique,model_name,context_window,price_input,price_output,"
        "price_cache,update\n"
        "m1,model-a,100000,1,2,0.1,\n"
        "m1,model-b,100000,1,2,0.1,\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Duplicate model_unique"):
        ModelTable.from_csv(csv_file)


def test_csv_rejects_extra_columns(tmp_path: Path) -> None:
    csv_file = tmp_path / "extra.csv"
    csv_file.write_text(
        "model_unique,model_name,window,price_input,price_output,"
        "price_cache,update\n"
        "m1,model-a,100000,1,2,0.1,,unexpected\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="extra columns"):
        ModelTable.from_csv(csv_file)


# ---------------------------------------------------------------------------
# 3. Cost calculations (Gemini & Grok)
# ---------------------------------------------------------------------------


def test_gemini_usage_cost_standard_and_batch() -> None:
    # G38: input=0.75, output=3.75, cache=0.075 ($ / 1M)
    usage = {
        "prompt_token_count": 1_500_000,
        "cached_content_token_count": 500_000,
        "tool_use_prompt_token_count": 0,
        "candidates_token_count": 200_000,
        "thoughts_token_count": 300_000,
    }

    std = Gemini.G38.usage_cost(usage, batch=False)
    assert std.input_tokens == 1_000_000
    assert std.cached_tokens == 500_000
    assert std.output_tokens == 200_000
    assert std.thinking_tokens == 300_000
    assert std.input_cost == Decimal("0.75")
    assert std.cached_cost == Decimal("0.0375")
    assert std.output_cost == Decimal("1.875")
    assert std.total_cost == Decimal("2.6625")

    batched = Gemini.G38.usage_cost(usage, batch=True)
    assert batched.total_cost == Decimal("1.33125")


def test_grok_usage_cost_standard_and_batch() -> None:
    # G45: input=2, output=6, cache=0.3 ($ / 1M)
    usage = {
        "promptTextTokens": 500_000,
        "cachedPromptTextTokens": 1_000_000,
        "completionTokens": 250_000,
        "reasoningTokens": 250_000,
        "totalTokens": 2_000_000,
    }

    std = Grok.G45.usage_cost(usage, batch=False)
    assert std.input_tokens == 500_000
    assert std.cached_tokens == 1_000_000
    assert std.output_tokens == 250_000
    assert std.thinking_tokens == 250_000
    assert std.input_cost == Decimal("1.0")
    assert std.cached_cost == Decimal("0.3")
    assert std.output_cost == Decimal("3.0")
    assert std.total_cost == Decimal("4.3")

    batched = Grok.G45.usage_cost(usage, batch=True)
    assert batched.total_cost == Decimal("2.15")


@pytest.mark.parametrize("model", [Gemini.G38, Grok.G45])
def test_empty_usage_returns_zero_cost(model: Model) -> None:
    breakdown = model.usage_cost({})
    assert breakdown.total_cost == Decimal("0")
