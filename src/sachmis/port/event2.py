# sachmis.contract.events (or wherever DataEvent is defined)
from dataclasses import dataclass
from enum import StrEnum

from ..data.arboreal import Tree
from ..data.conversation import Response


class SachmisEvent(StrEnum):
    """Centralized Event Names for Sachmis Core-to-Data routing"""

    RESPONSE_RECEIVED = "sachmis.response_received"
    TREE_EXTRACTION_REQUESTED = "sachmis.tree_extraction_requested"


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
