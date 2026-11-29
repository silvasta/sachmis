from pathlib import Path
from typing import Any, Literal

import networkx as nx
from sstcore.utils import ColorBox

from .base import ArborealError, ConversationError, DataOperationError

### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --
### Transfer and Operation
### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --

c: ColorBox = ColorBox.bold()


# TODO: figure out if handling here or in task
class DataRuntimeError(DataOperationError, RuntimeError):
    """Handle SproutOperator(maybe->SproutError), Uploader(maybe->ApiError)"""

    def __init__(self, message=None):
        # REFACTOR:
        if message is None:
            message = "Required Data not available within this setup!"
        super().__init__(message)


class DataInputOutputError(DataOperationError, IOError):
    """Handle CampOperator, MarkdownOperator"""

    def __init__(self, message=None):
        # REFACTOR:
        if message is None:
            message = "Required Data not available in FileSystem structure!"
        super().__init__(message)


### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --
### Conversation
### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --


class PromptError(ConversationError, ValueError):  # TODO: value?
    """Track Input Parsing and Layout Creation"""

    def __init__(self, message=None):
        # REFACTOR:
        if message is None:
            message = "Problems while processing Prompt"
        super().__init__(message)


class ResponseError(ConversationError, ValueError):  # TODO: value?
    """Track Output Parsing and Statistic Management"""

    def __init__(self, message=None):
        # REFACTOR:
        if message is None:
            message = "Problems while processing Response"
        super().__init__(message)


class TreeGraphError(ConversationError):
    """Ensure Observability of all DAGs at any Time"""

    def __init__(self, message: str, issue: str, **kwargs: Any):
        super().__init__(message, issue=issue, **kwargs)
        self.issue = issue
        self.message = message

    def _modify_if_needed(self, rows: list[str]) -> None:
        # TASK: cleanup, structure, sync with init args
        issue_color = (
            c.red
            if self.issue in ["cycle_detected", "missing_parent"]
            else c.yellow
        )
        rows.insert(1, f"{c.cyan('DAG Issue')}  {issue_color(self.issue)}")

        if "source_id" in self.kwargs and "target_id" in self.kwargs:
            src = (
                self.kwargs.get("source_partition", "")
                + " "
                + self.kwargs["source_id"]
            )
            tgt = (
                self.kwargs.get("target_partition", "")
                + " "
                + self.kwargs["target_id"]
            )
            rows.append(f"{c.magenta('Bad Link')}   {src} {c.r('->')} {tgt}")

        if "cycle_path" in self.kwargs:
            path_str = " -> ".join(
                [str(node) for node in self.kwargs["cycle_path"]]
            )
            rows.append(f"{c.red('Cycle')}      {path_str}")

    @classmethod
    def from_cycle(cls, graph: nx.DiGraph) -> TreeGraphError:
        """Factory method to safely attempt cycle extraction before raising"""
        try:
            cycle_edges = nx.find_cycle(graph)
            cycle_nodes = [edge[0] for edge in cycle_edges] + [
                cycle_edges[-1][1]
            ]
        except nx.NetworkXNoCycle:
            cycle_nodes = ["Unknown Path"]

        return cls(
            message="Directed Acyclic Graph validation failed. Graph contains cycles.",
            issue="cycle_detected",
            cycle_path=cycle_nodes,
            node_count=graph.number_of_nodes(),
        )


### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --
### Arboreal
### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --


class ArborealDataError(ArborealError):
    """Control internal State of Biome, Forest and Tree"""

    def __init__(
        self,
        issue: str,
        arbo: str = "Arboreal",
    ):
        super().__init__()
        self.issue: str = issue
        self.arbo: str = arbo


class ArborealTrackingError(ArborealError):
    """Control Global Distributed Location of Biome, Forest and Tree"""

    def __init__(
        self,
        file: Path,
        issue: Literal["Missing", "Exists"],
        arbo: str = "Arboreal",
    ):
        super().__init__(file=str(file), issue=issue, arbo=arbo)
        self.file: Path = file
        self.issue: str = issue
        self.arbo: str = arbo

    def _modify_if_needed(self, rows: list[str]) -> None:
        rows.append(f"{c.g(self.arbo + 'File')}{c.r(self.issue)}")
        rows.append(str(self.file))  # LATER: colorize?
