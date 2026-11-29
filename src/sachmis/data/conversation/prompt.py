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
from sstcore.contract.cli import CliDTO, GroupDTO, MarkdownDTO, PanelDTO
from sstcore.data import SstFile

from ...exceptions import PromptError
from ..files import Role, UploadFile
from .base import Conversation


class Prompt(Conversation):
    role: Role | None = None
    files: list[UploadFile] = Field(default_factory=list)
    images: list[SstFile] = Field(default_factory=list)

    content: str

    def attach_role(self, role: Role | None):
        self.role: Role | None = role

    def attach_files(self, files: list[UploadFile]):
        self.files: list[UploadFile] = files

    def attach_images(self, images: list[SstFile]):
        self.images: list[SstFile] = images

    @classmethod
    def from_md(cls, content: str) -> Self:
        """Create new Prompt from text and generate topic"""

        logger.info("Preparing Prompt from text input")

        if not content:
            raise PromptError(f"Empty or invalid Prompt! {content=}")

        topic: str = cls._find_topic(topic=topic, content=content)

        prompt: Self = cls(
            topic=topic, content=content, sprout_id=sprout_id, tree_id=tree_id
        )

        return prompt

    def _prepare_content(self):
        return self.content

    def _stem_args(self) -> tuple:
        return (self.sprout_id, self.topic)

    @staticmethod
    def _find_topic(topic: str | None, content: str) -> str:
        if topic:
            return topic
        if topic := Prompt.extract_topic(content):
            return topic
        return config().defaults.topic

    @staticmethod
    def extract_topic(prompt_text: str) -> str:
        """Find first line with content and create slug"""

        # IMPORTANT: topic extract
        # - find the location in the project to do this exactly 1 time
        # - cut the maximal length

        if lines := prompt_text.splitlines():
            first_non_empty_line: str | None = next(
                (line.strip() for line in lines if line.strip()), None
            )
            if first_non_empty_line:
                topic: str = slugify(first_non_empty_line, delim="-")
                return topic

        raise PromptError(f"Can't extract topic! {prompt_text=}")

    def __cli__(self) -> CliDTO:
        return GroupDTO(
            items=[
                PanelDTO(text=str(self), title=self.arbo_location()),
                MarkdownDTO(text=self.content),
            ],
        )
