"""
API Output

- later: compare and chain

"""

__all__: list[str] = [
    "Response",
]

from pydantic import Field

from ...forge.view import iret
from ._base import Conversation


@iret.response
class Response(Conversation):
    model: str
    remote_id: str
    previous_response_id: str | None

    # TASK: use EvaluatedCost or some other parts from there
    usage: dict = Field(default_factory=dict)

    def _prepare_content(self):
        return self.content

    def _stem_args(self) -> tuple:
        return (self.sprout_id, self.model, self.topic)
