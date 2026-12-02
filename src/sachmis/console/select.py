"""
Launch TUI Picker

.
"""

__all__: list[str] = [
    "model_family",  # RENAME:
    "model_from_scan",
    "file_registry",
    "role_path",
]


from pathlib import Path

from loguru import logger
from sstcore.console.select import ListSelectorApp, TreeSelectorApp
from sstcore.data.files import SstFiles
from sstcore.error import TuiSelectorError

from ..data.sprout_dto import SelectedSproutDTO, SproutSelectorDTO
from ..port.model import Model
from ..util import parse_raw_models


def all_models():  # REMOVE:
    return []


def model_family(
    models: list[Model] | None = None,
    multi_select: bool = True,
) -> list[Model]:
    """Select from list of raw Models"""
    models: list[Model] = models or all_models()

    items: dict[str, str] = {f"{model}": model.api_name for model in models}

    tui = ListSelectorApp(items=items, multi_select=multi_select)
    selected_models: list[str] | None = tui.run()

    if selected_models:
        logger.success(f"Selected {len(selected_models)=}")
        logger.debug(f"{selected_models=}")

        return parse_raw_models(selected_models)

    raise TuiSelectorError("No valid models parsed from input...")


def model_from_scan(
    models: list[SproutSelectorDTO], multi_select: bool = True
) -> list[SelectedSproutDTO]:
    """Select from list of Models with stored Information"""

    items: dict[str, str] = {
        model.selector_uuid: model.selector_display_name
        for model in models  # show value, return key
    }

    tui = ListSelectorApp(items=items, multi_select=multi_select)
    selected_uuids: list[str] | None = tui.run()

    if selected_uuids:
        selected_models: list[SelectedSproutDTO] = [
            SelectedSproutDTO.from_scan(model)
            for model in models
            if model.selector_uuid in set(selected_uuids)
        ]
        logger.success(f"Selected {len(selected_models)=}")

        return selected_models

    raise TuiSelectorError("No valid models parsed from input...")


def file_registry(files: SstFiles, root_name: str = "") -> list[Path]:
    # MOVE: sstcore?
    """Select from SstFiles by displaying Tree representation"""

    if selected_files := TreeSelectorApp(sst_tree=files.tree(root_name)).run():
        logger.success(f"Selected {len(selected_files)=}")
        return selected_files

    logger.warning("Selector closed with 0 selected Files")

    return []


def role_path(roles: list[Path]) -> Path:  # MOVE: sstcore, split to path
    """Select from Paths displayed by name and get 1 selected back"""

    items: dict[Path, str] = {role: role.name for role in roles}
    # LATER: provide advanced setup, statistic and selection

    if selected := ListSelectorApp(items=items, multi_select=False).run():
        logger.success(f"Selected {(role := Path(selected[0])).name}")
        return role
    raise TuiSelectorError
