"""
Define the Serializable Configuration

.
"""

__all__: list[str] = [
    "Names",
]


from functools import cached_property

from sstcore.system.config import SstNames
from sstcore.util.parse import SchemaName


class Names(SstNames):
    # Global file system - Home / Biome
    setting_file: str = "sachmis_config.json"
    biome_file: str = "biome.json"
    response_dir: str = "full_response"

    # Global and Local
    role_dir: str = "Roles"

    # Local file system - Base / Forest
    forest_file: str = "forest.json"
    camp_dir: str = "iret"
    oasis_dir: str = ".oasis"
    tree_dir: str = "Trees"
    file_dir: str = "Files"
    image_dir: str = "Images"

    # File system - rollout
    prompt: str = "prompt.md"

    # Patterns
    tree_pattern: str = "t_{tree_id}_{topic}"
    prompt_pattern: str = "p_{sprout_id}_{topic}"
    response_pattern: str = "r_{sprout_id}_{model}_{topic}"

    @cached_property
    def tree_stem(self) -> SchemaName:
        return SchemaName(pattern=self.tree_pattern)

    @cached_property
    def response_stem(self) -> SchemaName:
        return SchemaName(pattern=self.tree_pattern)

    @cached_property
    def prompt_stem(self) -> SchemaName:
        return SchemaName(pattern=self.tree_pattern)
