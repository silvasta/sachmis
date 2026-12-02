"""
Conversation - Prompt and Response dialog represented as bipartite DAG

- Main purpose is the Data Management of Chats by Prompt and Response
- Backbone for stable and secure Operation is the Graph Structure

"""

__all__: list[str] = [
    "Conversation",
    "Prompt",
    "Response",
]

from ._base import Conversation
from ._prompt import Prompt
from ._response import Response
