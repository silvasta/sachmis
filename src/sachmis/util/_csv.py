"""
Import the Provider Data

.
"""

__all__: list[str] = [
    "ModelTable",
    "load_gemini",
    "load_grok",
    "load_dummy",
]

import csv
from decimal import Decimal
from pathlib import Path
from typing import Self, reveal_type

from pydantic import ValidationError, model_validator
from sstcore.util.path import get_project_root

from sachmis.port.model import DummyModel, Model, Provider

from ..port.model._mixin import DummyMixin, GeminiMixin, GrokMixin, ModelMixin
from ._cost import ModelCost

_CONFIG_DIR: Path = get_project_root() / "configs"  # PARAM:


class ModelTable[M: ModelCost](ModelMixin):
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
                    raise ValueError(
                        f"{path}:{line_no}: extra columns found: {raw[None]}"
                    )
                raw_rows.append(raw)

        try:
            return cls.model_validate({"rows": raw_rows})
        except ValidationError as error:
            raise ValueError(f"Invalid CSV {path}\n{error}") from error

    # @classmethod
    # def load_map[E: Enum](cls, enum_cls: type[E], path: Path, /) -> dict[E, M]:
    #     """Load CSV and map rows to Enum members by member.value == model_unique"""
    #     table: Self = cls.from_csv(path)
    #     by_unique: dict[str, M] = {row.model_unique: row for row in table.rows}
    #     return {
    #         member: by_unique[member.value]
    #         for member in enum_cls
    #         if member.value in by_unique
    #     }
    #
    # def _load_map[E: Enum](self) -> dict[E, M]:
    #     """Load CSV and map rows to Enum members by member.value == model_unique"""
    #     by_unique: dict[str, M] = {row.model_unique: row for row in self.rows}
    #     return {
    #         member: by_unique[member.value]
    #         for member in self.enum_cls
    #         if member.value in by_unique
    #     }

    @classmethod
    def load_map(cls, filename) -> dict[Model, ModelCost]:
        path: Path = _CONFIG_DIR / filename
        table: Self = cls.from_csv(path)
        by_unique: dict[str, M] = {row.model_unique: row for row in table.rows}
        reveal_type(table.provider)
        return {
            member: by_unique[member.value]
            for member in (table.provider)
            # for member in type(table.provider)
            if member.value in by_unique
        }

    @classmethod
    def _load_map(cls, filename) -> dict[Provider, ModelCost]:
        path: Path = _CONFIG_DIR / filename
        table: Self = cls.from_csv(path)
        by_unique: dict[str, M] = {row.model_unique: row for row in table.rows}
        reveal_type(table.provider)
        return {
            member: by_unique[member.value]
            # for member in (table.provider)
            for member in type(table.provider)
            if member.value in by_unique
        }


class GrokTable(ModelTable, GrokMixin):
    @classmethod
    def load_map(cls, filename: str = "xai.csv") -> dict[Model, ModelCost]:
        table: Self = cls.from_csv(Path())
        reveal_type(table.provider)
        reveal_type(type(table.provider))
        for m in type(table.provider):
            reveal_type(m)
        return super().load_map(filename)


class GeminiTable(ModelTable, GeminiMixin):
    @classmethod
    def load_map(cls, filename: str = "google.csv") -> dict[Model, ModelCost]:
        return super().load_map(filename)


class DummyTable(ModelTable, DummyMixin):
    @classmethod
    def load_map(cls, *_, **__) -> dict[Model, ModelCost]:
        """Empty mock data"""
        return {
            m: ModelCost(
                model_unique=f"{m}",
                model_name=f"{m.name}-api",
                context_window=1000,
                price_input=Decimal(0),
                price_output=Decimal(0),
                price_cache=Decimal(0),
                update=None,
                batch_discount=Decimal(0),
            )
            for m in DummyModel
        }


# def load_dummy() -> dict[DummyModel, ModelCost]:
#     """Empty mock data"""
#     return {
#         m: ModelCost(
#             model_unique=f"{m}",
#             model_name=f"{m.name}-api",
#             context_window=1000,
#             price_input=Decimal(0),
#             price_output=Decimal(0),
#             price_cache=Decimal(0),
#             update=None,
#             batch_discount=Decimal(0),
#         )
#         for m in DummyModel
#     }

# def _load_csv[E: Model](
#     enum_cls: type[E], filename: str, /
# ) -> dict[E, ModelCost]:
#     return ModelTable.load_map(enum_cls, _CONFIG_DIR / filename)


# def load_gemini() -> dict[Gemini, ModelCost]:
#     return _load_csv(Gemini, "google.csv")
#
#
# def load_grok() -> dict[Grok, ModelCost]:
#     return _load_csv(Grok, "xai.csv")
