from pathlib import Path
from typing import Self

from loguru import logger
from sstcore import System
from sstcore.data import SstFile
from sstcore.exceptions import PropertyNotInitializedError
from sstcore.system import EventBus
from sstcore.utils.color import ColorBox

from ..define.events import ResponseDTO, TreeExtractionDTO
from ..exceptions import ArborealError, DataRuntimeError, SachmisDataError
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
#     payload = ResponseDTO(
#         response=response,
#         source_node=self.node_id,
#         metadata={"status": "complete"})
#     # 2. Fire and forget
#     self._system.emitter.make(SachmisEvent.RESPONSE_RECEIVED, self.sender)(payload)
# NEXT:yy
# NEXT:yy
# NEXT:yy


class DataManager:
    """Connect all DataOperators and React to Core Events"""

    _handler: SproutOperator | None = None  # LATER: prepare for multiple Trees
    _md_operator: MarkdownOperator | None = None
    _camp: CampManager | None = None
    _uploader: Uploader | None = None

    def __init__(self, system: System):
        """Setup dependencies and wire the EventBus"""
        self._system: System = system
        self._register_bus_handlers()

        self._md_operator = MarkdownOperator(system)
        self.biome_file: Path = self._system.config.paths.biome_file()
        logger.info(f"Biome: {self.biome_file}")  # TODO:

        self._system.printer(self)

    def _register_bus_handlers(self) -> None:
        """Map stateless event broadcasts to stateful data operations"""

        bus: EventBus = self._system.bus

        bus.subscribe(  # FIX:
            name=SachmisEvent.RESPONSE_RECEIVED,
            handler=self._on_response_received,
        )
        bus.subscribe(  # FIX:
            name=SachmisEvent.TREE_EXTRACTION_REQUESTED,
            handler=self._on_tree_extraction,
        )
        logger.info("DataManager: Successfully wired to EventBus")  # TODO:

    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --
    ### Event Handlers (The Switchboard)
    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --

    def _on_response_received(self, payload: ResponseDTO) -> None:
        """Triggered automatically when core finishes a response"""
        logger.debug(
            f"DataManager caught Response for node: {payload.source_node}"
        )

        self.handler.handle_response(payload.response)
        self.front.handle_response(payload.response)

        logger.success("Handled Response via EventBus")

    def _on_tree_extraction(self, payload: TreeExtractionDTO) -> None:
        """Triggered automatically when core needs tree data extracted"""
        topic = payload.topic or self.front.topic

        self.handler.extract_data_from_tree(
            payload.tree,
            prompt_text=self.front._prompt_text,
            topic=topic,
        )
        logger.success("Extracted tree data via EventBus")

    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --
    ### ContextManager stuff
    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --

    def __enter__(self) -> Self:
        logger.info("DataManager: Loading Data in Context")
        self._full_responses: list[SstFile] = []
        return self

    def __exit__(self, exception_type, exception_value, _exception_trace_back):
        logger.info("DataManager: Close data from context")
        c: ColorBox = ColorBox.bold()

        if exception_type is not None:
            error = exception_type.__name__
            logger.error(f"DataManager - {error}: {exception_value}")
            self._system.printer.header(
                f"{c.red(error)} {exception_value}",
                frame="red",
                subtitle=f"{self.colorful}",
                subtitle_align="right",
            )

            if issubclass(exception_type, ArborealError):
                # IMPORTANT: check if handle arbos separate, and what else
                logger.error(f"Context: {exception_value=}")
                logger.warning("State not saved!")
                return self.config.defaults.context.data_error_arboreal.swallow

            if issubclass(exception_type, SachmisDataError):
                # IMPORTANT: handle all Data issues here
                logger.error(f"SachmisDataError: {exception_value}")
                logger.warning("State not saved!")
                return self.config.defaults.context.data_error_sachmis.swallow

            logger.warning("State not saved!")

        if self._full_responses:
            self._attach_new_full_responses_to_biome()

        logger.info("DataManager: Clean Exit")

        return config().defaults.context.data_end.swallow

    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --
    ### Handlers
    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --

    def attach_handler(self, tracker: ArborealTracker[Tree]):
        # NEXT:
        self._handler = SproutOperator(tracker)
        logger.info(f"Attached: {self.handler.__class__.__name__}")

    @property
    def handler(self) -> SproutOperator:  # LATER: prepare for multiple Trees
        if self._handler is None:
            raise PropertyNotInitializedError("handler", "_handler")
        return self._handler

    # IDEA: just attach them regularly?
    @property
    def md_operator(
        self,
    ) -> MarkdownOperator:  # LATER: prepare for multiple Setups
        if self._md_operator is None:
            raise DataRuntimeError("SproutOperator not loaded!")
        return self._md_operator

    @property
    def camp(self) -> CampManager:
        if self._camp is None:
            raise DataRuntimeError("Camp not loaded!")
        return self._camp

    def attach_camp(self, camp: CampManager):
        self._camp: CampManager = camp
        logger.info(f"Attached: {camp.__class__.__name__}")

    @property
    def uploader(self) -> Uploader:
        if self._uploader is None:
            self._uploader = Uploader()
        return self._uploader

    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --
    ### Handler Communication
    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --

    def extract_from_tree(self, tree):
        self.handler.extract_data_from_tree(
            tree,
            prompt_text=self.front._prompt_text,
            topic=self.front.topic,
        )

    def load_files(self, files: list[UploadFile]):
        uploaded: list[UploadFile] = self.uploader.load_files(files)
        self.handler.prompt.attach_files(uploaded)

    def load_role(self, path: Path | None):
        role: Role | None = self.camp.load_role(path)
        self.handler.prompt.attach_role(role)

    def handle_response(self, response: Response):
        self.handler.handle_response(response)
        self.front.handle_response(response)
        logger.success("handled Response")

    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --
    ### Biome Level Tasks - remaining tasks
    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --

    def _add_temporary_full_response(self, text: str, path: Path) -> None:
        path.write_text(text)
        response: SstFile = SstFile(local_path=Path(path.name))
        self._full_responses.append(response)

    def _attach_new_full_responses_to_biome(self):

        with Biome.edit_mode(config().paths.biome_file()) as biome:
            biome.responses.extend(self._full_responses)

        logger.info(f"Attached {len(self._full_responses)} files to Biome")
        self._full_responses.clear()

    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --
    ### START of Representation
    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --

    def __repr__(self):
        manager: str = type(self).__name__
        return (  # LATER: check for loop over handlers, check {_handler!r}
            f"{manager}("
            f"_handler={self._handler}, "
            f"_md_operator={self._md_operator}, "
            f"_camp={self._camp}, "
            f"_uploader={self._uploader}"
            f")"
        )

    def _all_not_none_handler(self) -> list[str]:
        handlers: list = [
            self._handler,
            self._md_operator,
            self._camp,
            self._uploader,
        ]
        return [type(h).__name__ for h in handlers if h is not None]

    def __str__(self) -> str:
        return self._assemble_str(self._all_not_none_handler())

    def _assemble_str(self, all_handler: list[str] | None = None, manager=""):
        """Dispatch for __str__ and colorful: defaults for __str__"""
        _manager: str = manager or type(self).__name__
        _all_not_none_handler: list[str] = (
            all_handler
            if all_handler is not None
            else self._all_not_none_handler()
        )
        return f"{_manager}[{', '.join(_all_not_none_handler)}]"

    # TODO: View
    @property
    def colorful(self) -> str:
        c: ColorBox = ColorBox.bold()
        manager: str = c(type(self).__name__, color="royal_blue1")
        handler: list[str] = [
            c(handler, color="steel_blue1")
            for handler in self._all_not_none_handler()
        ]
        return c(self._assemble_str(handler, manager), color="white")
