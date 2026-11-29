from pathlib import Path
from typing import Literal

from sstcore import PathGuard
from sstcore.brick.format.time import day_count
from sstcore.system.config import SstPaths
from sstcore.util.path import recursive_root

from ..exceptions import ArborealTrackingError, NotInCampError
from .defaults import Defaults
from .names import Names

# AI: some parts are outdated, but the overall issue with composed paths should be visible
# - config.paths as interface was amazing so far, as well the file system operation safety!
# - the file here was somehow manageable, uncomfortable sometimes, but ok
# -> the idea is to create better visibility and scalability


class Paths(SstPaths):
    """Assemble Project Paths, ensure with PathGuard if needed"""

    _names: Names
    _defaults: Defaults

    @property
    def active_biome(self) -> bool:
        """Check if File of active Biome Exists"""
        return self.unconfirmed_biome_file.exists()

    @property
    @PathGuard.dir
    def biome_dir(self) -> Path:
        """Provide ensured Biome Dir relative to Home Setup"""
        return self.data_home / "biome"

    def biome_file(self, name: str | None = None) -> Path:
        """Provide ensured Path to active or assembled Biome File"""
        biome_file: Path = self._biome_file(name)
        try:  # TODO: use PathGuard.PathArgs!
            return PathGuard.file(target=biome_file)
        except FileNotFoundError as error:
            raise ArborealTrackingError(
                biome_file, issue="Missing", arbo="Biome"
            ) from error

    def _biome_file(self, name: str | None = None) -> Path:
        """Assemble unconfirmed Path for Biome"""
        filename: str = (
            self._names.biome_file
            if name is None
            else f"{name.rstrip('.json')}.json"  # name == stem!
        )
        return self.biome_dir / filename

    @property
    def unconfirmed_biome_file(self, name: str | None = None) -> Path:
        """Provide assembled Biome Path with value from Names"""
        return self._biome_file()

    @property
    def biome_files(self) -> set[Path]:
        """Provide Paths of all Biomes"""
        return set(self.biome_dir.glob("*.json"))

    @property
    def n_biome_files(self) -> int:
        """Show number of Biomes in Biome Dir"""
        return len(self.biome_files)

    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --

    @property
    def iret_camp_dir(self) -> Path:
        """Current Location in top folder of Camp?"""
        if root := recursive_root(
            path=Path.cwd(), indicator=self._names.camp_dir
        ):
            return root
        raise NotInCampError

    @property
    @PathGuard.dir
    def oasis_dir(self) -> Path:
        return self.iret_camp_dir / self._names.oasis_dir

    @property
    def forest_file(self) -> Path:
        return self.oasis_dir / self._names.forest_file

    @property
    def tree_dir(self) -> Path:
        return self.oasis_dir / self._names.tree_dir

    @PathGuard.unique(ensure_parent=True)
    def tree_file(self, id: int, topic: str) -> Path:
        # NEXT:
        # NEXT:
        # NEXT:
        tree_file: str = self._names.tree_stem(id, topic)
        return self.tree_dir / f"{tree_file}.json"

    @property
    @PathGuard.file(default_content="", raise_error=True)
    def input_prompt(self) -> Path:
        return Path.cwd() / self._names.prompt

    @property
    @PathGuard.dir
    def file_dir(self):
        return self.oasis_dir / self._names.file_dir

    @property
    @PathGuard.dir
    def image_dir(self):
        return self.oasis_dir / self._names.image_dir

    @property
    def local_file_dir(self):
        """Used for loading files automatically"""
        return Path.cwd() / self._names.file_dir

    @property
    def local_image_dir(self):
        """Used for loading images automatically"""
        return Path.cwd() / self._names.file_dir

    @property
    @PathGuard.dir
    def role_dir(self) -> Path:
        return self.data_home / self._names.role_dir.lower()

    def role_paths(
        self, mode: Literal["all", "local", "global"] = "all"
    ) -> list[Path]:
        roles: list[Path] = []
        if mode in ("all", "global"):
            roles.extend(self.role_dir.glob("*"))
        if mode in ("all", "local"):
            roles.extend(self.camp_role_dir.glob("*"))
        return roles

    @property
    @PathGuard.dir
    def camp_role_dir(self) -> Path:
        return self.oasis_dir / self._names.role_dir

    @property
    @PathGuard.dir
    def inactive_role_dir(self) -> Path:
        return self.role_dir.with_stem(f"inactive-{self.role_dir.stem}")

    def inactive_role_paths(
        self, mode: Literal["all", "local", "global"] = "all"
    ) -> list[Path]:
        i_camp_role_dir: Path = self.inactive_camp_role_dir
        return [
            *(self.inactive_role_dir.glob("*") if mode == "global" else []),
            *(i_camp_role_dir.glob("*") if mode == "local" else []),
        ]

    @property
    @PathGuard.dir
    def inactive_camp_role_dir(self) -> Path:
        return self.role_dir.with_stem(f"inactive-{self.camp_role_dir.stem}")

    @property
    @PathGuard.dir
    def full_response_dir(self) -> Path:
        return self.state_home / self._names.response_dir

    @PathGuard.unique
    def full_response(self, topic: str, model: str, suffix=".txt") -> Path:
        stem = f"{day_count()}_{model}_{topic}{suffix}"
        return self.full_response_dir / stem

    @PathGuard.unique(ensure_parent=True)
    def prompt_file(self, write_dir: Path, id: int, topic: str) -> Path:
        prompt_file: str = self._names.prompt_stem(id, topic)
        return write_dir / f"{prompt_file}.md"

    @PathGuard.unique(ensure_parent=True)
    def response_file(
        self, write_dir: Path, id: int, model: str, topic: str
    ) -> Path:
        response_file: str = self._names.response_stem(id, model, topic)
        return write_dir / f"{response_file}.md"
