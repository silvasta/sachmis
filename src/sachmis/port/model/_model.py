"""
Model Definition per Company (Provider)

-

"""

__all__: list[str] = [
    "Model",
    "Grok",
    "Gemini",
    "DummyModel",
]


from enum import Enum
from typing import Unpack as _U  # noqa: N814

from sstcore.brick.color.box import Colors
from sstcore.port._types import Types as _T  # noqa:N814
from sstcore.port.modulepath import ModulePath
from sstcore.port.solid import EnumField, SstEnumMeta

from ._data import CostCalculating, Eval, EvaluatedCost, ModelData
from ._provider import Provider

_c = Colors()


class Model(Enum, metaclass=SstEnumMeta):
    """Define general properties for models of all providers"""

    data = EnumField[CostCalculating]()

    def usage_cost(self, usage: _T.StrMap, **tkw: _U[Eval]) -> EvaluatedCost:
        return self.data.evaluate(usage, **tkw)

    @property
    def provider(self) -> Provider:
        raise NotImplementedError

    @property
    def api_name(self) -> str:
        return self.data.model_name

    @property
    def context_window(self) -> int:
        return self.data.context_window

    @property
    def unique(self) -> str:
        """Unique bidirectional identifier for single model"""
        # LATER: confirm self.name.lower()==self.value
        return f"{self.provider.unique}-{self.name.lower()}"

    @property
    def clinput(self) -> str:
        return f"-{self.provider.unique} {self.value}"

    def __str__(self) -> str:
        return f"{type(self).__name__}::{self.name}"

    def __repr__(self) -> str:
        return f"{self}[{self.clinput}]"

    def __rich__(self) -> str:
        _cp = self.provider.color
        return f"{_cp(self)}[{_c.a(self.clinput)}]"


class Grok(Model):
    """Define the Grok xAI API Model access Parameter"""

    G47 = "g47"
    G46 = "g46"
    G45 = "g45"
    G43 = "g43"
    G420M = "g420"
    G420N = "g42n"
    G420R = "g42r"
    GCF1 = "gcf1"

    data = EnumField[ModelData].imports(
        path=ModulePath.parse("sachmis.util.cost:GrokTable.load_map"),
    )

    @property
    def provider(self) -> Provider:
        return Provider.XAI


class Gemini(Model):
    """Define the Gemini API Model access Parameter"""

    G4A = "g4a"
    G4C = "g4c"
    G4H = "g4h"
    G4N = "g4n"
    G38 = "g38"

    data = EnumField[ModelData].imports(
        path=ModulePath.parse("sachmis.util.cost:GeminiTable.load_map"),
    )

    @property
    def provider(self) -> Provider:
        return Provider.GOOGLE


class DummyModel(Model):
    """Test Model without any API calls"""

    D1 = "d1"
    D2 = "d2"
    F34 = "f34"

    @property
    def provider(self) -> Provider:
        return Provider.DUMMY

    data = EnumField[ModelData].imports(
        path=ModulePath.parse("sachmis.util.cost:DummyTable.load_map"),
    )
