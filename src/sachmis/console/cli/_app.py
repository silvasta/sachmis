"""
Assemble the App

-
"""

__all__: list[str] = [
    "app",
]


from sstcore.console import SafeTyper
from sstcore.console.tools import cli_tools
from sstcore.system.boot import sst_system_loader

from ...system.config import config_loader
from ...system.event import bus_loader
from . import _command, _subapp, fire, thunder
from ._handler import attach_error_handler

app = SafeTyper(
    name="sachmis",
    help="CLI for direct communication with LLMs",
    system_loader=sst_system_loader(
        config_loader=config_loader(),
        bus_loader=bus_loader(),
    ),
)

# core
app.command()(thunder.strike)
app.command()(fire.ignite)

# important
app.command()(_command.init)

# utils
app.command("models")(_command.model_display)
app.command("config")(_command.config_details)

# nested
app.add_typer(_subapp.files)
app.add_typer(_subapp.biome)
app.add_typer(_subapp.forest)
app.add_typer(cli_tools)


attach_error_handler(app)  # TODO: other attach

app.system.printer.success("Handler Attached to SafeTyper")  # REMOVE: at final
