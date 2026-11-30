"""
Define the Bus Data

.
"""

from dataclasses import dataclass

from ...data.arboreal import Tree  # WARN:
from ...data.conversation import Response  # WARN:


@dataclass(frozen=True, slots=True)
class ResponseDTO:
    """Heavy DTO carrying full conversation responses and metadata"""

    response: Response
    source_node: str
    metadata: dict[str, str]


@dataclass(frozen=True, slots=True)
class TreeExtractionDTO:
    """DTO for instructing DataManager to extract from a specific Tree"""

    tree: Tree
    # The topic and prompt_text can be dynamically passed or
    # omitted if the MarkdownOperator inherently knows them.
    topic: str | None = None
