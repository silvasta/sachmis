"""
Combine the Core of the Sachmis Core

- prepare full execution

"""

from sachmis.port.event.name import LaunchEvent

__all__: list[str] = [
    "Fire",
    "load_model",
]


from collections import deque
from contextlib import AbstractContextManager, ExitStack
from typing import Self

from loguru import logger
from sstcore.port.event.emit import BoundLog, LogEmit

from ..data import DataManager
from ..data.conversation import SelectedSproutDTO
from ..data.conversation.fusion import SproutPackage
from ..port.model import DummyModel, Gemini, Grok, Model
from ..system import SachmisSystem
from ..system.config._defaults import ModelParam
from . import launch
from .agent import Agent, GeminiAgent, GrokAgent
from .agent._dummy import DummyAgent
from .context import ForestExtractor, TreeExtractor
from .sprout import Sprout


def load_model(sprout: Sprout, param: ModelParam | None = None) -> Agent:
    """Create Execution Agent from Enum Family Agent"""

    model: Model = sprout.model
    logger.debug(f"Dispatching {model=} with {param=}")  # TODO: emit or remove?

    if isinstance(model, Grok):
        sprout.data.uploader.prepare(target=f"{model}")
        return GrokAgent(sprout, param)

    if isinstance(model, Gemini):
        sprout.data.uploader.prepare(target=f"{model}")
        return GeminiAgent(sprout, param)

    if isinstance(model, DummyModel):
        return DummyAgent(sprout, param)

    raise ValueError(f"Unknown {model=}")


class Fire(AbstractContextManager):
    """Lead the CLI execution of the fire command"""

    def __init__(self, system: SachmisSystem):
        self.system: SachmisSystem = system
        self.log: LogEmit[BoundLog] = system.emitter.make(
            event=LaunchEvent.CAP_READY,  # TODO: better event names...
            sender="Fire",
        )
        self.stack: ExitStack[bool | None] = ExitStack()
        self.agents: list[Agent] = []

    def __enter__(self) -> Self:
        self.data: DataManager = self.stack.enter_context(
            DataManager(self.system)
        )
        self.forest: ForestExtractor = self.stack.enter_context(
            ForestExtractor(self.data)
        )
        self.log.info("ForestExtractor: Stacked to Context")

        self.tree: TreeExtractor = self.stack.enter_context(
            TreeExtractor(data=self.data)
        )
        self.log.info("TreeExtractor: Stacked to Context")

        self.log.success("capstone.Fire session is ready")
        return self

    def load_models(self, models: list[SelectedSproutDTO]) -> list[Agent]:
        self.log.info(f"Start of loading: {models=}")

        self.agents: list[Agent] = []

        for model in models:
            package: SproutPackage = self.data.handler.prepare_package(model)
            sprout = Sprout(package, self.data)
            self.agents.append(load_model(sprout))

        self.log.info(f"Loaded: {self.agents=}")

        return self.agents

    def launch(self, use_async=False, dry_run=False):
        # IMPORTANT: save launch
        # TASK: catch!
        launch.models(self.agents, use_async, dry_run)

    def __exit__(self, exc_type, exc_val, exc_tb):
        # NEXT: ensure Fire.__exit__
        return self.stack.__exit__(exc_type, exc_val, exc_tb)

    def __repr__(self):
        name = f"{type(self).__name__}Contex"  # TODO: replace Contex->Session?
        if hasattr(self.stack, "_exit_callbacks"):
            if isinstance(self.stack._exit_callbacks, deque):
                stack = f"{len(self.stack._exit_callbacks)} Stacks"
        else:
            stack = "Exitstack"  # TODO: is this empty? name it like that
        models = f"{len(self.agents)} loaded Agents"
        return f"{name} with {stack} and {models}"
