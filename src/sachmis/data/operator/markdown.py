from enum import StrEnum, auto
from pathlib import Path

from loguru import logger
from sstcore import PathGuard, System
from sstcore.contract.event import EventName
from sstcore.data import SstFile
from sstcore.system.emit import ViewEmitter
from sstcore.utils.color import ColorBox

from ...config import SachmisConfig
from ...config.models import uniques as model_uniques
from ...exceptions import SachmisDataError
from ...system.event1 import DataEvent
from ...utils import model_from_unique
from ..conversation import Prompt, Response
from ..files import MarkdownRegistry


class Status(StrEnum):
    """Govern the file system Operation Strategy and Execution"""

    # NEXT: define proper status and link actions here!

    UNDEFINED = auto()
    ROOT = auto()
    SINGLE = auto()
    LONG = auto()
    CROWD = auto()


class MarkdownOperator:
    """Scan Filesystem, load Prompt, write Response, if needed in new Folder"""

    status: Status = Status.UNDEFINED
    write_dir: Path = Path.cwd()

    result_files: list[Path] = []

    def __init__(self, system: System):
        self._system: System = system
        self.sender: str = type(self).__name__
        self._view: ViewEmitter = self._system.emitter.make_view(self.sender)

        self._load_prompt_text()  # LATER: optional
        self.scan_forest()

    def _load_prompt_text(self):
        self.input_prompt_path: Path = self._config.paths.input_prompt
        self._log(f"reading prompt text from: {self.input_prompt_path=}")
        _prompt_text: str = self.input_prompt_path.read_text()
        self._log("loading prompt")
        self._prompt: Prompt = Prompt.from_md(content=_prompt_text)
        self._log(f"Loaded {self._prompt}")

    def scan_forest(self):
        """Build Registry with FileTree of Forest Front View Files"""

        self.registry: MarkdownRegistry = MarkdownRegistry.ready()
        # NEXT:
        # NEXT:
        # NEXT:
        # NEXT:
        # NEXT:
        # NEXT:
        # NEXT:

    def models(self) -> list[SproutSelectorDTO]:
        """Provide Successor Models from CWD for Selection"""

        model_select_data: list[SproutSelectorDTO] = []

        sprout_groups: dict[str, list[SstFile]] = (
            self.registry.get_sprout_groups()
        )
        logger.info(f"Found {len(sprout_groups.keys())} Sprouts in CWD")

        for _sprout_id_keyword, sprout_files in sprout_groups.items():
            targets: dict[str, SstFile] = self._filter_by_model(sprout_files)
            model_select_data.extend(self._create_select_data(targets))

        return model_select_data

    def _create_select_data(
        self, targets: dict[str, SstFile]
    ) -> list[SproutSelectorDTO]:
        return [
            self._create_model_select_data(unique, file)
            for unique, file in targets.items()
        ]

    def _create_model_select_data(
        self, model_unique: str, file: SstFile
    ) -> SproutSelectorDTO:
        logger.debug(f"creating ModelSelectData for {model_unique=}: {file}")

        if not (model := model_from_unique(model_unique)):
            raise SachmisDataError(f"Bad Parameter in {file}")

        return SproutSelectorDTO.from_file(
            model=model,
            tree_id=id_keywords_backwards("tree", file.keywords),
            sprout_id=id_keywords_backwards("sprout", file.keywords),
        )

    def _filter_by_model(
        self, sprout_files: list[SstFile]
    ) -> dict[str, SstFile]:
        filtered_files: dict[str, SstFile] = {}
        for file in sprout_files:
            if model_unique := file.keywords & model_uniques():
                logger.debug(f"found: {model_unique=}")
                if len(model_unique) != 1:
                    raise SachmisDataError("strange keyword matching...")
                filtered_files[model_unique.pop()] = file
        return filtered_files

    def handle_response(self, response: Response):
        logger.info(f"Handling {response=}")
        self.response = response

        if self.status == Status.UNDEFINED:
            # TASK: check usage or need for Status???
            # - maybe outsource Actions to that
            self._check_cwd_and_tasks()
            self.rotate_prompt(response.sprout_id, response.topic)

        response_file: Path = config().paths.response_file(
            self.write_dir, response.sprout_id, response.model, response.topic
        )
        logger.info(response_file)

        response_file.write_text(response.content)

    def _check_cwd_and_tasks(self):

        if config().paths.cwd_in_top_dir:
            self.status: Status = Status.ROOT
            self.action_init()
            return

        models: set[str] = self.registry.get_model_at_path()

        if len(models) == 1:  # WARN: ignores multitple of same model
            self.status: Status = Status.SINGLE
            self.action_chain()
        # TASK: dispatch for long
        #  case Status.LONG:
        #     if self.has_selected:
        #         self.action_dig()
        #       else: stay()?
        else:
            self.status: Status = Status.CROWD
            self.action_dig()

    def rotate_prompt(self, sprout_id: int, topic: str):
        # TODO: self.topic or topic? drop at least 1
        prompt_path: Path = config().paths.prompt_file(
            self.write_dir, sprout_id, topic
        )
        PathGuard.rotate(
            source=self.input_prompt_path, target=prompt_path, reset=True
        )
        # Generate new empty prompt in target dir
        prompt_path.with_name(self.input_prompt_path.name).touch()
        logger.debug(f"prompt rotated: {prompt_path}")

    def action_init(self):
        """Setup new tree dir"""
        printer.header(f"Start of Init: {self.status}", frame="purple")

        tree_stem: str = config().names.tree_stem(
            self.response.tree_id, self.response.topic
        )
        printer(tree_stem)
        # IDEA: delayed and applied by decorator at path generation?
        self.write_dir: Path = PathGuard.dir(tree_stem)
        logger.info(f"Target Dir created: {tree_stem}")

    def action_chain(self):
        """Make a single prompt (line) longer"""
        # Nothing required
        printer.header(f"Start of Chain: {self.status}", frame="purple")

    def action_dig(self):
        """Make new subfolder and copy existing prompt/response"""
        printer.header(f"Start of Dig: {self.status}", frame="purple")

        previous_stem = config().names.response_stem(
            self.response.sprout_id,
            self.response.model,
            self.response.topic,
        )
        self.write_dir: Path = PathGuard.dir(previous_stem)
        logger.info(f"Target Dir created: {previous_stem}")

    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --
    ### START of Representation
    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --

    # TODO: View

    def __repr__(self):
        front: str = type(self).__name__
        return (
            f"{front}("
            f"scanned_tree_id={self.scanned_tree_id}, "
            f"_topic={self._topic!r}, "
            f"status={self.status}, "
            f"write_dir={self.write_dir}, "
            f"result_files_count={len(self._result_files)}"
            f")"
        )

    def __str__(self) -> str:
        return self._assemble_str()

    def _assemble_str(self, status="", write_dir=None, front=""):
        """Dispatch for __str__ and colorful: defaults for __str__"""
        _front: str = front or type(self).__name__

        _status = status or self.status
        _write_dir = write_dir or self._relative_write_dir()
        _result_files = f"{len(self._result_files)} result files written"

        return f"{_front}[{_status} at {_write_dir}, {_result_files}]"

    def _relative_write_dir(self) -> Path:
        return PathGuard.relative(
            target=self.write_dir, root=config().paths.base_dir, strict=False
        )

    @property
    def colorful(self) -> str:
        c: ColorBox = ColorBox.with_mode("bold")
        front: str = c.magenta(type(self).__name__)
        # LATER: dispatch by status (inside Status)
        status = c.cyan(self.status)
        # LATER: provide path formatting better than this
        write_dir = printer._format(self._relative_write_dir())
        return c.white(self._assemble_str(status, write_dir, front))

    @property
    def _cli(self) -> str:
        return self.colorful

    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --
    ### END of Representation
    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --
    def result_files_relative(
        self,
        root_dir: Path | None = None,
    ) -> list[Path]:
        """Provide relative Paths of already written result files"""
        return list(
            PathGuard.relative(target=path, root=root_dir, strict=False)
            for path in self.result_files
        )

    @property
    def _config(self) -> SachmisConfig:
        return self._system.config

    def _log(
        self,
        message: str,
        event: EventName = DataEvent.TRACE,
        level: str = "DEBUG",
        **extra,
    ) -> None:
        self._system.emitter.log(
            event, self.sender, message, level=level, **extra
        )
