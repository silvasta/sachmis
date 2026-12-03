"""
Show the Enum Definitions

- Provider
- Model
  - Grok
  - Gemini
  - Dummy

"""

from sstcore import printer

from sachmis.port.model import DummyModel, Gemini, Grok, Model, Provider


def _str_repr_raw(x):
    # FIX: azure overwrite of printer
    from rich import print as printer

    printer("STR_", end=" ")
    printer(str(x))
    printer("REPR", end=" ")
    printer(repr(x))
    printer("RAW_", end=" ")
    printer(x)
    print()


_all = [
    Provider,
    Model,
    Gemini,
    Grok,
    DummyModel,
]

for enum in _all:
    printer.title(enum.__name__)
    for member in enum:
        printer(f"{member.unique=}")
        _str_repr_raw(member)
