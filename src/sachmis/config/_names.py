from typing import ClassVar

from sstcore.config import SstNames
from sstcore.utils.parse.name.schema import SchemaName

# ======================
# Name Schemas
# ======================


class TreeNameSchema(SchemaName):
    pattern: ClassVar[str] = "t_{tree_id}_{topic}"
    tree_id: int
    topic: str

    @property
    def id_keyword(self) -> str:
        return f"tree_id_{self.tree_id}"


class PromptNameSchema(SchemaName):
    pattern: ClassVar[str] = "p_{sprout_id}_{topic}"
    sprout_id: int
    topic: str

    @property
    def id_keyword(self) -> str:
        return f"sprout_id_{self.sprout_id}"


class ResponseNameSchema(SchemaName):
    pattern: ClassVar[str] = "r_{sprout_id}_{model}_{topic}"
    sprout_id: int
    model: str
    topic: str

    @property
    def id_keyword(self) -> str:
        return f"sprout_id_{self.sprout_id}"


class Names(SstNames):
    project: str = "sachmis"

    # ... other config ...

    tree_pattern: str = "t_{tree_id}_{topic}"
    prompt_pattern: str = "p_{sprout_id}_{topic}"
    response_pattern: str = "r_{sprout_id}_{model}_{topic}"

    # Schema classes (preferred way going forward)
    TreeName: type[TreeNameSchema] = TreeNameSchema
    PromptName = PromptNameSchema
    ResponseName = ResponseNameSchema

    # Optional: keep thin convenience methods
    def tree_name(self, tree_id: int, topic: str) -> TreeNameSchema:
        return TreeNameSchema(tree_id=tree_id, topic=topic)

    def prompt_name(self, sprout_id: int, topic: str) -> PromptNameSchema:
        return PromptNameSchema(sprout_id=sprout_id, topic=topic)

    def response_name(
        self, sprout_id: int, model: str, topic: str
    ) -> ResponseNameSchema:
        return ResponseNameSchema(
            sprout_id=sprout_id, model=model, topic=topic
        )
