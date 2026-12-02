"""
Define and Register ErrorHandler for closing the CLI with Grace

- Finally handle (display) when already everything is lost

"""

__all__: list[str] = [
    "attach_error_handler",
]


from sstcore import printer
from sstcore.console import SafeTyper
from sstcore.error import TuiSelectorError

from ...error import ArborealError, SachmisLaunchError


def attach_error_handler(app: SafeTyper) -> None:
    # TASK: find better attach
    """Binds all global error handlers to the CLI engine"""

    # TODO: bind proper ErrorHandler to SafeTyper with Bus connection

    @app.errors.attach()
    # TODO: better handling
    def handle_launch(error: SachmisLaunchError):
        printer.warn(f"{printer.danger('Problem!', color='red')} {error=}")

    @app.errors.attach()
    # MOVE: to sstcore for their internal Errors
    def handle_tui_selector(error: TuiSelectorError):
        printer.danger(f"Selector failed: {error}")

    @app.errors.attach()
    # TODO: better handling
    def handle_arboreal_file(error: ArborealError):
        printer.danger(f"Critical Arboreal I/O Error: {error}")
