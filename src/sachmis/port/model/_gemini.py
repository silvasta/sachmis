"""
Define the Gemini API Model access Parameter

.
"""

__all__: list[str] = [
    "Gemini",
]


from sstcore.port.modulepath import ModulePath
from sstcore.port.structures._enumfield import EnumField

from ._base import Model, Provider
from ._pricing import ModelData


class Gemini(Model):
    G4A = "g4a"
    G4C = "g4c"
    G4H = "g4h"
    G4N = "g4n"
    G38 = "g38"

    data = EnumField[ModelData].imports(
        path=ModulePath.parse("sachmis.util._cost:load_gemini"),
    )

    @property
    def provider(self) -> Provider:
        return Provider.GOOGLE
