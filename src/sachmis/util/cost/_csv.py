"""
Import the Provider Data

.
"""

__all__: list[str] = [
    "ModelTable",
    "GrokTable",
    "GeminiTable",
    "DummyTable",
]

import csv
from decimal import Decimal
from pathlib import Path
from typing import ClassVar, Self

from pydantic import ValidationError, model_validator
from sstcore.port.empty import MayNot
from sstcore.util.path import get_project_root

from ...port import _mixin
from ...port.model import Model
from ._cost import DummyCost, GeminiCost, GrokCost, ModelCost

CONFIG_DIR: Path = get_project_root() / "configs"  # PARAM:


class ModelTable[M: ModelCost](_mixin.ModelMixin):
    filename: ClassVar[str]
    rows: tuple[M, ...]

    @model_validator(mode="after")
    def _ensure_unique_ids(self) -> Self:
        seen: set[str] = set()
        duplicates: list[M] = []
        for row in self.rows:
            if row.model_unique in seen:
                duplicates.append(row)
            else:
                seen.add(row.model_unique)
        if duplicates:
            raise ValueError(f"Duplicate model_unique in CSV: {duplicates}")
        return self

    @classmethod
    def from_csv(cls, path: Path, *, delimiter: str = ",") -> Self:
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            _reader = csv.DictReader(f, delimiter=delimiter)
            if not _reader.fieldnames:
                raise ValueError(f"CSV file is empty: {path}")

            _reader.fieldnames = [name.strip() for name in _reader.fieldnames]
            raw_rows: list[dict[str, str | None]] = []
            for line_no, raw in enumerate(_reader, start=2):
                if None in raw:
                    # AI: when is this ever useful?
                    # - the idea is to have a csv-table with many rows and cols, more or at least as many as needed
                    # - if some data is currently unused, I don't want to remove it from the csv
                    # - the csv is like all data and the Provider and Model decide what is actually used
                    raise ValueError(
                        f"{path}:{line_no}: extra columns found: {raw[None]}"
                    )
                raw_rows.append(raw)

        try:
            return cls.model_validate({"rows": raw_rows})
        except ValidationError as error:
            raise ValueError(f"Invalid CSV {path}\n{error}") from error

    @classmethod
    def load_map(cls, filename: MayNot[str] = None) -> dict[Model, M]:
        path: Path = CONFIG_DIR / (filename or cls.filename)
        table: Self = cls.from_csv(path)
        by_unique: dict[str, M] = {row.model_unique: row for row in table.rows}
        return {
            member: by_unique[member.value]
            for member in cls.model_enum
            if member.value in by_unique
        }


class GrokTable(ModelTable[GrokCost], _mixin.GrokMixin):
    filename: ClassVar[str] = "xai.csv"


class GeminiTable(ModelTable[GeminiCost], _mixin.GeminiMixin):
    filename: ClassVar[str] = "google.csv"


class DummyTable(ModelTable[DummyCost], _mixin.DummyMixin):
    @classmethod
    def load_map(cls, filename: MayNot[str] = None) -> dict[Model, DummyCost]:
        _ = filename
        return {
            m: DummyCost(
                model_unique=f"{m}",
                model_name=f"{m.name}-api",
                context_window=1000,
                price_input=Decimal(0),
                price_output=Decimal(0),
                price_cache=Decimal(0),
                update=None,
                batch_discount=Decimal(0),
            )
            for m in cls.model_enum
        }
