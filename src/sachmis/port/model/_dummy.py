"""
Test Model without any API calls

-
"""

__all__: list[str] = [
    "DummyModel",
]

from sstcore.port.modulepath import ModulePath
from sstcore.port.solid import EnumField

from ._base import Model, Provider
from ._pricing import ModelData


class DummyModel(Model):
    D1 = "d1"
    D2 = "d2"
    F34 = "f34"

    @property
    def provider(self) -> Provider:
        return Provider.DUMMY

    data = EnumField[ModelData].imports(
        path=ModulePath.parse("sachmis.util._cost:load_dummy"),
    )
