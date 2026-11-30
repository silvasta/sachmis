"""
Define the Grok xAI API Model access Parameter

.
"""

__all__: list[str] = [
    "Grok",
]

# IDEA: implement:
# - grok-imagine-video
# - Realtime API, text and audio ($3/hour)
# - Text to Speech


from sstcore.port.modulepath import ModulePath
from sstcore.port.solid import EnumField

from ._base import Model, Provider
from ._pricing import ModelData


class Grok(Model):
    G47 = "g47"
    G46 = "g46"
    G45 = "g45"
    G43 = "g43"
    G420M = "g420"
    G420N = "g42n"
    G420R = "g42r"
    GCF1 = "gcf1"

    data = EnumField[ModelData].imports(
        path=ModulePath.parse("sachmis.util._cost:load_grok"),
    )

    @property
    def provider(self) -> Provider:
        return Provider.XAI
