"""
Utils

.
"""

__all__: list[str] = [
    "parse_ch_date",
    "OptionalDate",
]


from datetime import date, datetime
from typing import Annotated

from pydantic import BeforeValidator

type OptionalDate = Annotated[date | None, BeforeValidator(parse_ch_date)]


def parse_ch_date(value: object) -> date | None:
    if value is None or isinstance(value, date):
        return value
    if isinstance(value, str):
        return (
            datetime.strptime(stripped, "%d.%m.%Y").date()
            if (stripped := value.strip())
            else None
        )
    # LATER: maybe return None?
    raise ValueError(f"Unknown OptionalDate: {value=}")
