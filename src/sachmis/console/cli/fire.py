"""
Execute the Quick-Shot Single Task Pipeline

- fire at any location with local purpose and any agents needed

"""

__all__: list[str] = [
    "ignite",
    "confirm",
]


from pathlib import Path

# from loguru import emit_log
from sstcore.console import sargs
from sstcore.data.files import SstFile
from sstcore.port.printer import Print
from sstcore.system.event import LogEmitter
from typer import Context

from ...core import capstone
from ...core.agent import Agent
from ...data import DataManager
from ...data.files import UploadFile
from ...data.operator import CampManager
from ...data.sprout_dto import SelectedSproutDTO
from ...error import DataRaiser
from ...system import SachmisSystem
from ...util.parse import parse_raw_models
from .. import select
from . import _args, _scroll

DEBUG = True


def ignite(
    ctx: Context,
    # Arguments
    models: _args.Models = None,
    # sprout: _args.Sprout = False, # TODO: some partial select
    # Options for task selection
    pick_role: _args.PickRole = True,
    files: sargs.Files = None,
    pick_file: _args.PickFile = False,
    images: _args.Images = None,
    pick_image: _args.PickImage = False,
    # General Options
    use_async: _args.Async = False,
    dry_run: sargs.DryRun = False,
    direct_fire: _args.Fire = False,
):
    """Prepare Models with Local Prompt and Fire"""

    system: SachmisSystem = ctx.obj["system"]
    printer: Print = system.printer
    emit_log: LogEmitter = system.emitter.log

    with capstone.Fire(system) as session:
        model_selection: list[SelectedSproutDTO] = _prepare_modelargs(
            system, session, models
        )
        agents: list[Agent] = session.load_models(model_selection)

        # TODO: show models here first...? (skip file/image early on failed model selection)

        file_selection: list[UploadFile] = _prepare_fileargs(
            system, session.data.camp, files, pick_file
        )
        session.data.load_files(file_selection)

        image_selection: list[SstFile] = _prepare_imageargs(
            system, session.data.camp, images, pick_image
        )
        session.data.handler.prompt.attach_images(image_selection)

        role: Path | None = _prepare_role(system, pick_role)
        session.data.load_role(role)

        if not direct_fire and not confirm(system, agents, session.data):
            return

        emit_log.info("Ready to Fire")

        session.launch(use_async, dry_run)

        printer.success("Models finished to run, storing data, au revoir!")
        printer.title("Paths of generated Files")
        printer(paths := session.data.md_operator.result_files_relative())

        # TODO: improve nvim handling
        printer(f"nvim {' '.join(str(p) for p in paths)}")

    emit_log.info("All processes finished")


def confirm(
    system: SachmisSystem, selected: list[Agent], data: DataManager, /
) -> bool:

    printer: Print = system.printer
    printer.special("Summary of Release")

    # TODO: printer(prompt) maybe with a title, but otherwise use CliDTO on Prompt.__cli__
    printer.title(f"Prompt - {(prompt := data.handler.prompt)}")
    printer.md(prompt.content)

    printer.lines.len(
        name="Models",
        lines=[model.model.api_name for model in selected],
    )
    printer.lines(
        header=f"Role: {prompt.role.path.stem if prompt.role else 'No role selected!'}",
        title="Role",
        lines=[
            prompt.role.content if prompt.role else "build more roles in camp"
        ],
    )
    printer.lines.len(
        name="Files",
        lines=[file.name for file in prompt.files],
    )
    printer.lines.len(
        name="Images",
        lines=[image.name for image in prompt.images],
    )
    _scroll.model_table(selection=[model.sprout.model for model in selected])

    printer.danger("Last check before deployment")

    match input("type 'ok' to launch: "):
        case "ok":
            printer.special("send API request now!", style="green")
            return True
        case _:  # LATER: check case "r" == "reload" again
            printer.warn("see you when prompt and command chain is ready!")
            return False


def _prepare_modelargs(
    system: SachmisSystem,
    session: capstone.Fire,
    models: list[str] | None,
    multi_select=True,
) -> list[SelectedSproutDTO]:

    emit_log: LogEmitter = system.emitter.log

    if models and (parsed_models := parse_raw_models(models)):
        text = f"{len(parsed_models)} Models parsed for Pipeline"
        system.printer.header(text)
        return SelectedSproutDTO.from_zero(parsed_models)

    match len(scanned_models := session.data.md_operator.models()):  # TEST:
        case 0:
            emit_log.debug("Scanned zero")
            return SelectedSproutDTO.from_zero(
                select.model_family(multi_select=True)
            )
        case 1:
            emit_log.debug("Scanned one")
            return [SelectedSproutDTO.from_scan(scanned_models.pop())]
        case _:
            emit_log.debug("Scanned multiple")
            return select.model_from_scan(
                models=scanned_models,
                multi_select=multi_select,
            )


def _prepare_fileargs(  # CHECK: files and images, simple function from Camp
    system: SachmisSystem,
    camp: CampManager,
    files: list[Path] | None,
    pick_file: bool,
) -> list[UploadFile]:

    system.printer.title("Preparing Files...")
    emit_log: LogEmitter = system.emitter.log

    prepared_files: list[UploadFile] = []

    if pick_file:  # Pick first to avoid picking as well new added files
        selected_files: list[Path] = select.file_registry(files=camp.files)
        for path in selected_files:
            match len(file := camp.files.get_files_by_path(path)):
                case 0:
                    emit_log.error(f"File not found in UploadRegistry: {path}")
                case 1:
                    file: UploadFile = file[0]
                    prepared_files.append(file)
                    emit_log.debug(f"added new file: {file}")
                case _:
                    emit_log.error(f"Multiple files with: {path}, {file=}")

    prepared_files.extend(camp.prepare_and_load(files))
    system.printer.title(
        f"...{len(prepared_files)} files selected for pipeline"
    )

    return prepared_files


def _prepare_imageargs(
    system: SachmisSystem,
    camp: CampManager,
    images: list[Path] | None,
    pick_image: bool,
) -> list[SstFile]:  # LATER:: as function of camp

    emit_log: LogEmitter = system.emitter.log
    system.printer.title("Preparing Images...")

    prepared_images: list[SstFile] = []

    if pick_image:  # TODO: use ListSelector? or unify with _prepare_fileargs
        selected_images: list[Path] = select.file_registry(files=camp.images)
        for path in selected_images:
            match len(file := camp.images.by_path(path)):
                case 0:
                    emit_log.error(f"File not found in UploadRegistry: {path}")
                case 1:
                    file: SstFile = file[0]  # ty:ignore (wait for parametrization)
                    prepared_images.append(file)
                    emit_log.debug(f"added new file: {file!r}")
                case _:
                    emit_log.error(f"Multiple files with: {path}, {file=}")

    if images:  # Mirror = copy for CLI provided links
        prepared_images.extend(camp.images.mirror_from_path(source=images))

    if (local_files := system.config.paths.local_file_dir).exists():
        camp.images.absorb_from_path(local_files)

    for image in prepared_images:
        if not image.confirm_local_status(camp.images.root_dir):
            raise DataRaiser.io(image.path, "Missing Image!")

    system.printer.md(
        f"...{len(prepared_images)} images selected for pipeline"
    )

    return prepared_images


def _prepare_role(system: SachmisSystem, pick_role: bool) -> Path | None:

    emit_log: LogEmitter = system.emitter.log
    system.printer.title("Preparing Role...")

    if pick_role:
        role: Path = select.role_path(
            system.config.paths.role_paths(mode="all")  # PARAM:
        )
        emit_log.info(f"Selected Role: {role.stem}")
    else:
        emit_log.info("no role selected and no picker")
        role = None

    return role
