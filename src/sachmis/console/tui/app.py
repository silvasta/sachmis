"""
IMPROOOVE::!!!

...

"""

__all__: list[str] = [
    "StartScreen",
    "SachmisApp",
]


from loguru import logger
from sstcore.util.log import setup_logging
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.screen import Screen
from textual.widgets import Static


def main():
    setup_logging()  # REMOVE:
    with logger.catch():  # REMOVE:
        logger.info("Launch Combined TUI")
        tui = SachmisApp()
        tui.run()


class StartScreen(Screen):
    BINDINGS = [
        ("escape", "app.pop_screen", "Pop screen"),
    ]

    def compose(self) -> ComposeResult:
        yield Static(" Screen ", id="title")
        yield Static("Your advertisement could be here")
        yield Static("Press any key to continue [blink]_[/]", id="any-key")


class SachmisApp(App):
    """project description"""

    CSS_PATH = "sachmis.tcss"
    _BINDINGS: list[Binding] = [
        Binding("ctrl+z", "suspend_process"),
    ]
    _SCREENS: dict[str, type[Screen]] = {
        # mount screens that should be installed here
        "start_screen": StartScreen,
    }

    def on_mount(self) -> None:
        """Run on app start."""
        self.title: str = "sachmis"
        self.sub_title: str = "hello"
        # Push the start screen
        self.push_screen("start_screen")
        logger.info("TUI Mounted successfully")
