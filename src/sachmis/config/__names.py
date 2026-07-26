from collections.abc import Iterator
from contextlib import suppress
from pathlib import Path
from typing import ClassVar, Literal

from pydantic import ValidationError
from sstcore.config import SstNames
from sstcore.utils.parse import SchemaName

# ── identity schemas (filesystem ↔ model) ───────────────────────────


class TreeName(SchemaName):
    pattern: ClassVar[str] = "t_{tree_id}_{topic}"
    tree_id: int
    topic: str

    kind: ClassVar[str] = "tree"
    label: ClassVar[str] = "Tree"

    @property
    def tag_id(self) -> str:
        return f"{self.kind}_id_{self.tree_id}"

    def tags(self) -> set[str]:
        return {self.tag_id, self.label}


class PromptName(SchemaName):
    pattern: ClassVar[str] = "p_{sprout_id}_{topic}"
    sprout_id: int
    topic: str

    kind: ClassVar[str] = "sprout"
    label: ClassVar[str] = "Prompt"

    @property
    def tag_id(self) -> str:
        return f"{self.kind}_id_{self.sprout_id}"

    def tags(self) -> set[str]:
        return {self.tag_id, self.label}


class ResponseName(SchemaName):
    pattern: ClassVar[str] = "r_{sprout_id}_{model}_{topic}"
    sprout_id: int
    model: str
    topic: str

    kind: ClassVar[str] = "sprout"
    label: ClassVar[str] = "Response"

    @property
    def tag_id(self) -> str:
        return f"{self.kind}_id_{self.sprout_id}"

    def tags(self) -> set[str]:
        return {self.tag_id, self.label, self.model}


# Union helpers — single extension point for the registry
type FileName = TreeName | PromptName | ResponseName
FILE_NAME_TYPES: tuple[type[FileName], ...] = (
    TreeName,
    PromptName,
    ResponseName,
)


def parse_file_name(name: str | Path) -> FileName | None:
    """First matching SchemaName, else None."""
    stem = name if isinstance(name, str) else name.stem  # extension-safe
    # Prefer from_name on full name/path so strip_extension stays in parser
    for cls in FILE_NAME_TYPES:
        with suppress(ValueError, ValidationError, AttributeError):
            return cls.from_name(stem)
    return None


def parse_file_name_strict(name: str | Path) -> FileName:
    if parsed := parse_file_name(name):
        return parsed
    raise ValueError(f"unrecognized file name: {name!r}")


def walk_name_schemas(path: Path) -> Iterator[tuple[int, FileName]]:
    """
    Yield (level, schema) for each path part that is a known name.
    level=1 is the nearest parent segment ... actually we enumerate parts.
    """
    for level, part in enumerate(path.parts, start=1):
        if schema := parse_file_name(part):
            yield level, schema


def find_above[T: FileName](path: Path, cls: type[T]) -> T | None:
    """Nearest matching schema in path parts (any direction via parts)."""
    for part in path.parts:
        with suppress(ValueError, ValidationError, AttributeError):
            return cls.from_name(part)
    return None


def context_tags(path: Path) -> set[str]:
    """
    Hierarchy tags for a sprout file: tree id, optional nested prompts, level.
    Replaces _from_sprout_to_tree string building.
    """
    tags: set[str] = set()
    tree_seen = False

    # parents only — location context, not the file itself
    for level, parent in enumerate(path.parents, start=1):
        name = parent.name
        if prompt := _safe(PromptName, name):
            tags.add(f"P{level}_{prompt.tag_id}")
        if tree := _safe(TreeName, name):
            tags |= tree.tags()
            tags.add(f"L{level}")
            tree_seen = True
            break

    if not tree_seen:
        raise ValueError(f"no tree above: {path}")
    return tags


def _safe[T: SchemaName](cls: type[T], name: str | Path) -> T | None:
    with suppress(ValueError, ValidationError, AttributeError):
        return cls.from_name(name)


def id_from_tags(target: Literal["tree", "sprout"], keywords: set[str]) -> int:
    """
    Reverse of tag_id — no separate IdKeywordSchema required if tags stay stable.
    tag format: '{kind}_id_{int}'
    """
    prefix = f"{target}_id_"
    for kw in keywords:
        if kw.startswith(prefix):
            return int(kw.removeprefix(prefix))
    raise ValueError(f"no {target} id in {keywords=}")


# ── project name constants (non-pattern) ─────────────────────────────


class Names(SstNames):
    project: str = "sachmis"

    setting_file: str = "sachmis_config.json"
    biome_file: str = "biome.json"
    response_dir: str = "full_response"
    role_dir: str = "Roles"

    forest_file: str = "forest.json"
    camp_dir: str = "iret"
    hidden_dir: str = ".oasis"
    tree_dir: str = "Trees"
    file_dir: str = "Files"
    image_dir: str = "Images"
    prompt: str = "prompt.md"

    # Optional overrides — applied once at config load if you want user patterns
    # tree_pattern: str = TreeName.pattern  # only if you must stay settings-driven

    # Class handles for Paths / callers (no ParsedName factories)
    Tree: ClassVar[type[TreeName]] = TreeName
    Prompt: ClassVar[type[PromptName]] = PromptName
    Response: ClassVar[type[ResponseName]] = ResponseName

    def tree_stem(self, tree_id: int, topic: str) -> str:
        return str(TreeName(tree_id=tree_id, topic=topic))

    def prompt_stem(self, sprout_id: int, topic: str) -> str:
        return str(PromptName(sprout_id=sprout_id, topic=topic))

    def response_stem(self, sprout_id: int, model: str, topic: str) -> str:
        return str(ResponseName(sprout_id=sprout_id, model=model, topic=topic))


if __name__ == "__main__":
    # print(parse_file_name("test"))
    TreeName.from_name("t_7_algebra.json")  # strip_extension=True
    TreeName.from_name(Path(".../t_7_algebra.json"))
    str(TreeName(tree_id=7, topic="algebra"))  # "t_7_algebra"
    # TreeName.try_from_name(x)
