"""
API Output

- later: compare and chain

"""

__all__: list[str] = [
    "Response",
]

from pydantic import Field

from .base import Conversation

# FIX: config


class Response(Conversation):
    model: str
    remote_id: str
    previous_response_id: str | None
    # TASK: visualize usage
    usage: dict = Field(default_factory=dict)

    content: str  # LATER: other data types

    def _prepare_text_from_content(self):
        return self.content

    def _assemble_stem(self) -> str:
        return config().names.response_stem(
            id=self.sprout_id, model=self.model, topic=self.topic
        )
