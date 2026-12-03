from collections.abc import Iterable
from pathlib import Path
from typing import Self

from sstcore.brick.color.box import Colors
from sstcore.brick.reflect import clsname
from sstcore.data.files import SstFile
from sstcore.error import PropertyNotInitializedError
from sstcore.system.boot import SystemMixin

from sachmis.port.event.name import DataEvent, TaskEvent
from sachmis.system import SachmisSystem

from ..error import ArborealError, DataRaiser, SachmisDataError
from ..port.event.dto import ResponseDTO, TreeExtractionDTO
from .arboreal import ArborealTracker, Biome, Tree
from .conversation import Response
from .files import Role, UploadFile
from .operator import CampManager, MarkdownOperator, SproutOperator
from .uploader import Uploader

# TASK: check and compare: what if Forest has other Biome than before?

# NEXT:yy
# NEXT:yy
# NEXT:yy
# from sachmis.contract.events import SachmisEvent, ResponseDTO
# def finish_execution(self, response: Response):
#     # 1. Package the heavy data
#     event = ResponseDTO(
#         response=response,
#         source_node=self.node_id,
#         metadata={"status": "complete"})
#     # 2. Fire and forget
#     self.system.emitter.make(SachmisEvent.RESPONSE_RECEIVED, self.sender)(event)
# NEXT:yy
# NEXT:yy
# NEXT:yy


class DataManager(SystemMixin):
    """Connect all DataOperators and React to Core Events"""

    _handler: SproutOperator | None = None  # LATER: prepare for multiple Trees
    _md_operator: MarkdownOperator | None = None
    _camp: CampManager | None = None
    _uploader: Uploader | None = None

    def __init__(self, system: SachmisSystem):
        """Setup dependencies and wire the Bus"""
        super().__init__(system, DataEvent.ORCHESTRATE)
        self._register_bus_handlers()
        self._md_operator = MarkdownOperator(system)
        self.biome_file: Path = self.system.config.paths.biome_file()
        self.log.info(f"Biome: {self.biome_file}")  # TODO:

        self.print(self)  # TODO: __cli__ view

    #  LINE: -- Handlers -- -- - -- -- - -- -- - -- -- - -- -- - -- --

    # STRATEGY: create Registry or Fields for Operators!

    @property
    def handler(self) -> SproutOperator:  # LATER: prepare for multiple Trees
        if self._handler is None:
            raise PropertyNotInitializedError("handler", "_handler")
        return self._handler

    # IDEA: just attach them regularly? (OUTDATED)
    @property
    def md_operator(
        self,
    ) -> MarkdownOperator:  # LATER: prepare for multiple Setups
        if self._md_operator is None:
            raise DataRaiser.runtime("SproutOperator not loaded!")
        return self._md_operator

    @property
    def camp(self) -> CampManager:
        if self._camp is None:
            raise DataRaiser.runtime("Camp not loaded!")
        return self._camp

    @property
    def uploader(self) -> Uploader:
        if self._uploader is None:
            self._uploader = Uploader(self.system)
        return self._uploader

    def attach_handler(self, tracker: ArborealTracker[Tree]):
        # NEXT:
        self._handler = SproutOperator(tracker)
        self.log.info(f"Attached: {self.handler.__class__.__name__}")

    def attach_camp(self, camp: CampManager):
        self._camp: CampManager = camp
        self.log.info(f"Attached: {camp.__class__.__name__}")

    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --
    # NEXT: resolve
    ### Biome Level Tasks - remaining tasks
    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --

    def _add_temporary_full_response(self, text: str, path: Path) -> None:
        path.write_text(text)
        response: SstFile = SstFile(path=Path(path.name))
        self._full_responses.append(response)

    def _attach_new_full_responses_to_biome(self):

        with Biome.edit_mode(self.config.paths.biome_file()) as biome:
            biome.responses.extend(self._full_responses)

        self.log.info(f"Attached {len(self._full_responses)} files to Biome")
        self._full_responses.clear()

    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --
    # TASK: resolve
    ### Handler Communication
    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --

    def extract_from_tree(self, tree):
        self.handler.extract_data_from_tree(
            tree,
            prompt_text=self.md_operator._prompt_text,
            topic=self.md_operator.topic,
        )

    def load_files(self, files: list[UploadFile]):
        uploaded: list[UploadFile] = self.uploader.load_files(files)
        self.handler.prompt.attach_files(uploaded)

    def load_role(self, path: Path | None):
        role: Role | None = self.camp.load_role(path)
        self.handler.prompt.attach_role(role)

    def handle_response(self, response: Response):
        self.handler.handle_response(response)
        self.md_operator.handle_response(response)
        self.log.success("handled Response")

    #  LINE: -- Context -- -- - -- -- - -- -- - -- -- - -- -- - -- --

    def __enter__(self) -> Self:
        self.log.info("Loading Data in Context")  # TODO: event name
        self._full_responses: list[SstFile] = []  # TODO: Gate
        return self

    def __exit__(self, _type, error, _tb):
        self.log.info("Close data from context")  # TODO: event name

        if error is not None:
            self.log.error(f"Incoming Error: {error!r}")
            self.print.dip.red(
                clsname(error), f"Message: {error}", topic=self.__rich__()
            )

            if issubclass(type(error), ArborealError):
                # TASK: check if handle arbos separate, and what else
                self.log.error(f"Context: {error=}")  # TODO: event name
                self.log.warning("State not saved!")  # TODO: event name
                return self.config.defaults.context.data_error_arboreal.swallow

            if issubclass(type(error), SachmisDataError):
                # TASK: handle all Data issues here
                self.log.error(f"SachmisDataError: {error=}")
                self.log.warning("State not saved!")  # TODO: event name
                return self.config.defaults.context.data_error_sachmis.swallow

            self.log.warning("State not saved!")

        if self._full_responses:
            self._attach_new_full_responses_to_biome()

        self.log.info("DataManager: Clean Exit")  # TODO: event name

        return self.config.defaults.context.data_end.swallow

    #  LINE: -- Active Bus Handlers -- -- - -- -- - -- -- - -- -- - -- -- - --

    def _register_bus_handlers(self) -> None:
        """Map stateless event broadcasts to stateful data operations"""

        self.system.bus.subscribe(self._on_response, pattern=TaskEvent.PROCESS)
        self.system.bus.subscribe(self._on_treeload, pattern=TaskEvent.EXTRACT)
        self.log.info("DataManager: Successfully wired to Bus")  # TODO:

    def _on_response(self, event: ResponseDTO) -> None:
        # IMPORTANT: this is the crucial pipeline!
        """Triggered automatically when core finishes a response"""
        # TODO: event name?
        self.log.debug(f"Caught Response for node: {event.source_node}")

        self.handler.handle_response(event.response)
        self.md_operator.handle_response(event.response)

        # TODO: event name
        self.log.success("Handled Response via Bus")

    def _on_treeload(self, event: TreeExtractionDTO) -> None:
        # IMPORTANT: this is the crucial pipeline!
        """Triggered automatically when core needs tree data extracted"""
        topic = event.topic or self.md_operator.topic

        self.handler.extract_data_from_tree(
            event.tree,
            prompt_text=self.md_operator._prompt_text,
            topic=topic,
        )
        # TODO: event name
        self.log.success("Extracted tree data via Bus")

    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --
    ### START of Representation
    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --

    # TASK: __cli__ for directly printing ... ?
    # TASK: __log__ for directly serializing ... ? (maybe same as __repr__)

    @property  # TODO: HandlerRegistry
    def _active_handlers(self) -> list[str]:
        handlers: list = [
            self._handler,
            self._md_operator,
            self._camp,
            self._uploader,
        ]
        return [handler for handler in handlers if handler is not None]

    def __str__(self) -> str:
        return self._concat_name()

    def __rich__(self) -> str:
        _c = Colors()
        return self._concat_name(
            name=_c.azure(type(self).__name__),
            handlers=(_c.teal(handler) for handler in self._active_handlers),
        )

    def _concat_name(self, name="", handlers: Iterable[str] = ()):
        # LATER: use sstcore.brick.format.ColoredName
        """Sync __str__ and __rich__: defaults for str, colors for rich"""
        _name = name or type(self).__name__
        _handlers: Iterable[str] = handlers or [
            f"{handler}" for handler in self._active_handlers
        ]
        return f"{_name}[ 󰩐 {', '.join(_handlers)}]"

    def __repr__(self):  # TODO: use some of the sstcore mixins or views
        manager: str = type(self).__name__
        return (
            f"{manager}("
            f"_handler={self._handler}, "
            f"_md_operator={self._md_operator}, "
            f"_camp={self._camp}, "
            f"_uploader={self._uploader}"
            f")"
        )
