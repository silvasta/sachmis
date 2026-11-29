"""
Test Model without any API calls

-
"""

__all__: list[str] = [
    "DummyModel",
]

from ._base import Model, Provider


class DummyModel(Model):
    D1 = "d1"
    D2 = "d2"
    F34 = "f34"

    @property
    def provider(self) -> Provider:
        return Provider.DUMMY

    @property
    def api_name(self) -> str:
        return {
            DummyModel.D1: "d1-pro",
            DummyModel.D2: "d1-flash",
            DummyModel.F34: "F34-flash",
        }[self]
