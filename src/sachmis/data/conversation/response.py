"""
API Output

- later: compare and chain

"""

__all__: list[str] = [
    "Response",
]

from pydantic import Field
from sstcore.contract.cli import (
    CliDTO,
    GroupDTO,
    MarkdownDTO,
    PanelDTO,
    TableDTO,
)

from .base import Conversation


class Response(Conversation):
    model: str
    remote_id: str
    previous_response_id: str | None
    usage: dict = Field(default_factory=dict)

    def _prepare_content(self):
        return self.content

    def _stem_args(self) -> tuple:
        return (self.sprout_id, self.model, self.topic)

    def __cli__(self) -> CliDTO:
        return GroupDTO(
            items=[
                PanelDTO(text=str(self), title=self.arbo_location()),
                MarkdownDTO(text=self.content),
                TableDTO.from_col_dicts(cols=self.usage),
            ],
        )
