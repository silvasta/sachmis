"""
API Input

- later: predefined layouts

"""

__all__: list[str] = [
    "Prompt",
]

from typing import Self

from boltons.strutils import slugify
from loguru import logger
from pydantic import Field
from sstcore.data.files import SstFile

from ...error import PromptError
from ...forge.view import iret
from ..files import Role, UploadFile
from ._base import Conversation


@iret.prompt
class Prompt(Conversation):
    role: Role | None = None
    files: list[UploadFile] = Field(default_factory=list)
    images: list[SstFile] = Field(default_factory=list)

    content: str
    # IDEA: ClassVar[System]

    def _prepare_content(self):
        return self.content

    def _stem_args(self) -> tuple:
        return (self.sprout_id, self.topic)

    def attach_role(self, role: Role | None):
        """Placeholder for later on more advanced Role"""
        self.role: Role | None = role

    def attach_files(self, files: list[UploadFile]):
        self.files: list[UploadFile] = files

    def attach_images(self, images: list[SstFile]):
        self.images: list[SstFile] = images

    @staticmethod
    def extract_topic(prompt_text: str, /, *, default: str = "") -> str:
        """Find first line with content and create topic from slug"""

        if lines := prompt_text.splitlines():
            first_non_empty_line: str | None = next(
                (line.strip() for line in lines if line.strip()), None
            )
            if first_non_empty_line:
                topic: str = slugify(first_non_empty_line, delim="-")
                return topic
            # WARN: StopIteration raise here?

        if default:
            return default

        raise PromptError(f"Can't extract topic! {prompt_text=}")

    @classmethod
    def from_md(cls, content: str, /, default_topic: str = "") -> Self:
        """Create new Prompt from text and generate topic"""
        sprout_id, tree_id = 0, 0  # NEXT: fix this!

        # MOVE: to caller?
        logger.info("Preparing Prompt from text input")

        if not content:
            raise PromptError(f"Empty or invalid Prompt! {content=}")

        return cls(
            topic=cls.extract_topic(content, default=default_topic),
            content=content,
            sprout_id=sprout_id,
            tree_id=tree_id,
        )
