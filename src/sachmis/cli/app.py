"""
Assemble the App

-
"""

from sstcore.console import SafeTyper
from sstcore.console.tools import cli_tools
from sstcore.system.boot import sst_bus_loader, sst_system_loader

from ..config import config_loader
from ..system.registry import register_sachmis_handlers
from . import command, subapp
from .fire import fire
from .handlers import attach_exception_handlers
from .thunder import thunder

app = SafeTyper(
    name="sachmis",
    help="CLI for direct communication with LLMs",
    system_loader=sst_system_loader(
        config_loader=config_loader(),
        bus_loader=sst_bus_loader(
            bus_registration=register_sachmis_handlers,
            use_default_registration=True,
        ),
    ),
)

# core
app.command()(thunder)
app.command()(fire)

# important
app.command()(command.init)

# utils
app.command("models")(command.model_display)
app.command("config")(command.config_details)

# nested
app.add_typer(subapp.files)
app.add_typer(subapp.biome)
app.add_typer(subapp.forest)
app.add_typer(cli_tools)


attach_exception_handlers(app)

app.system.printer.success("Handler Attached to SafeTyper")
