"""
Import the Provider Data

.
"""

__all__: list[str] = [
    "ModelRow",
    "ModelTable",
    "load_model_data",
]

import csv
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from pathlib import Path
from typing import Annotated, Any, Self

from pydantic import (
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    ValidationError,
    model_validator,
)

from sachmis.port.model._pricing import ModelData

type OptionalDate = Annotated[date | None, BeforeValidator(_parse_ch_date)]


class ModelRow(BaseModel):
    # LATER: resolve this shit, duplicated dataclass...
    model_config = ConfigDict(extra="allow", str_strip_whitespace=True)

    model_unique: str = Field(min_length=1)
    model_name: str = Field(min_length=1)
    window: int = Field(gt=0)
    price_input: Decimal = Field(ge=0)
    price_output: Decimal = Field(ge=0)
    price_cache: Decimal = Field(ge=0)
    update: OptionalDate = None

    def to_model_data(self) -> ModelData:
        return ModelData(
            model_unique=self.model_unique,
            model_name=self.model_name,
            window=self.window,
            price_input=self.price_input,
            price_output=self.price_output,
            price_cache=self.price_cache,
            update=self.update,
        )


def _empty_to_none(value: Any) -> Any:
    if isinstance(value, str) and not value.strip():
        return None
    return value


def _parse_ch_date(value: Any) -> Any:
    value = _empty_to_none(value)
    if isinstance(value, str):
        return datetime.strptime(value.strip(), "%d.%m.%Y").date()
    return value


class ModelTable(BaseModel):
    rows: tuple[ModelRow, ...]

    @model_validator(mode="after")
    def _ensure_unique_ids(self) -> Self:
        seen: set[str] = set()
        dupes = [
            r.model_unique
            for r in self.rows
            if r.model_unique in seen or seen.add(r.model_unique)
        ]
        if dupes:
            raise ValueError(f"Duplicate model_unique in CSV: {dupes}")
        return self

    @classmethod
    def from_csv(cls, path: Path, *, delimiter: str = ",") -> Self:
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f, delimiter=delimiter)
            if not reader.fieldnames:
                raise ValueError(f"CSV file is empty: {path}")

            # Strip whitespace around header names (" model_name" -> "model_name")
            reader.fieldnames = [name.strip() for name in reader.fieldnames]

            rows: list[ModelRow] = []
            for line_no, raw in enumerate(reader, start=2):
                print(f"{line_no=}::{raw=}")
                if None in raw:
                    raise ValueError(
                        f"{path}:{line_no}: extra columns found: {raw[None]}"
                    )
                try:
                    rows.append(ModelRow.model_validate(raw))
                except ValidationError as error:
                    print(f"{error=}")
                    raise ValueError(
                        f"Invalid row at {path}:{line_no}\n{error}"
                    ) from error

        return cls(rows=tuple(rows))


def load_model_data[E: Enum](
    enum_cls: type[E],
    path: Path,
) -> dict[E, ModelData]:
    """Load CSV and map rows to Enum members by member.value == model_unique."""
    table = ModelTable.from_csv(path)
    by_unique = {row.model_unique: row.to_model_data() for row in table.rows}

    result: dict[E, ModelData] = {}
    for member in enum_cls:
        if member.value in by_unique:
            result[member] = by_unique[member.value]
    return result
