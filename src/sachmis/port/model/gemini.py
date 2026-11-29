"""
Define the Gemini API Model access Parameter

.
"""

__all__: list[str] = [
    "Gemini",
]

# IDEA: https://ai.google.dev/gemini-api/docs/robotics-overview


from sstcore.brick.color.box import Colors

from ._base import Model, Provider

c = Colors()


class Gemini(Model):
    # IMPORTANT: filllllll
    # IMPORTANT: filllllll
    # IMPORTANT: filllllll
    # IMPORTANT: filllllll
    G3 = "g3"
    G3I = "g3i"
    GR = "gr"
    G38 = "g38"

    @property
    def provider(self) -> Provider:
        return Provider.GOOGLE

    @property
    def api_name(self) -> str:
        return {
            Gemini.G3: "gemini-3.1-pro-preview",
            Gemini.G3I: "gemini-3-pro-image-preview",
            Gemini.GR: "gemini-robotics-er-1.6-preview",
            Gemini.G38: "gemini-3.8-flash",
        }[self]
