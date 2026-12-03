"""
Check how the ModelMixins work with Pydantic

-
"""

from typing import Annotated

from pydantic import BaseModel, BeforeValidator
from sstcore import printer

from sachmis.port.model import DummyModel, Model, Provider


class Data(BaseModel):
    provider: Provider
    model: Model


data = Data(provider=Provider.DUMMY, model=DummyModel.D2)

printer.panel(data)

dumped = data.model_dump_json(indent=2)

printer(dumped)


def fail():
    loaded = Data.model_validate_json(dumped)
    printer(loaded)


def parse_provider(value: object) -> Provider:
    return Provider(value)


def parse_model(value: object) -> Model:
    return Model(value)


ProviderA = Annotated[
    Provider,
    BeforeValidator(parse_provider),
]
ModelA = Annotated[
    Provider,
    BeforeValidator(parse_model),
]


class Data2(BaseModel):
    provider: Provider
    # NEXT: figure out how to deserialize model parsable
    model: ModelA


data2 = Data2(provider=Provider.DUMMY, model=DummyModel.D1)

printer.panel(data2)

dumped2 = data2.model_dump_json(indent=2)

printer(dumped2)


loaded2 = Data2.model_validate_json(dumped2)
printer(loaded2)
