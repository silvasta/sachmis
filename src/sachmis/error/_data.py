"""
Define the Errors for the Data Pipeline

-
"""

__all__: list[str] = [
    "DataRaiser",
    #
    "GraphRaiser",
    "TreeGraphError",
    #
    "ConversationRaiser",
    "PromptError",
    "ResponseError",
    #
    "ArborealRaiser",
    "ArborealDataError",
    "ArborealTrackingError",
]


from pathlib import Path
from typing import Any, Literal

import networkx as nx
from sstcore.brick.color.box import Colors
from sstcore.port._error import RaiserField, RaiserMeta, RaiserParams
from sstcore.port.color import Painter

from ._base import ArborealError, ConversationError, DataOperationError

#  LINE: -- Transfer and Operation -- -- - -- -- - -- -- - -- -- - -- -- - -- --


c = Colors()


class DataRaiser(metaclass=RaiserMeta):
    """Raisers for filesystem and pipeline data operations"""

    _error = DataOperationError

    runtime = RaiserField[[str]](
        RuntimeError,
        "{detail}",
        test_input=("Required data not available within this setup.",),
    )
    io = RaiserField[[Path, str]](
        OSError,
        "Filesystem error at {path}: {detail}",
        test_input=(Path("/tmp/camp/oasis.json"), "file not readable"),
    )


#  LINE: -- Conversation -- -- - -- -- - -- -- - -- -- - -- -- - -- --


class TreeGraphError(ConversationError):
    """Ensure Observability of all DAGs at any Time"""

    def __init__(self, message: str, issue: str, **kwargs: Any):
        super().__init__(message, issue=issue, **kwargs)
        self.issue = issue
        self.message = message

    @property
    def critical(self) -> bool:
        return self.issue in {"cycle_detected", "missing_parent"}

    @property
    def issue_color(self) -> Painter:
        return c.red if self.critical else c.yellow

    def _modify_if_needed(self, rows: list[str]) -> None:
        kw: dict[str, Any] = self.params.kwargs.dict
        rows.insert(1, f"{c.a('DAG Issue')}  {self.issue_color(self.issue)}")

        if "source_id" in kw and "target_id" in kw:
            _src = kw.get("source_partition", "") + " " + kw["source_id"]
            _trg = kw.get("target_partition", "") + " " + kw["target_id"]
            _row = f"{c.p('Bad Link')}   {_src} {c.r('->')} {_trg}"
            rows.append(_row)

        if cycle_path := kw.get("cycle_path"):
            path: str = " -> ".join(map(str, cycle_path))
            rows.append(f"{c.red('Cycle')}      {path}")

    @classmethod
    def from_cycle(cls, graph: nx.DiGraph) -> TreeGraphError:
        """Factory method to safely attempt cycle extraction before raising"""
        try:
            _cycle_edges = nx.find_cycle(graph)
            _nodes = [edge[0] for edge in _cycle_edges] + [_cycle_edges[-1][1]]
        except nx.NetworkXNoCycle:
            _nodes = ["Unknown Path"]

        return cls(
            message="DAG Validation failed, Graph contains Cycles!",
            issue="cycle_detected",
            cycle_path=_nodes,
            node_count=graph.number_of_nodes(),
        )


class GraphRaiser(metaclass=RaiserMeta):
    """Raisers for conversation DAG validation."""

    _error = TreeGraphError

    @RaiserField.deco(
        KeyError,
        "Node {node_id!r} references missing parent {parent_id!r}",
        test_input=("n_42", "n_00"),
    )
    def missing_parent(
        node_id: str,  # noqa:N805
        parent_id: str,
        /,
    ) -> RaiserParams:
        return RaiserParams.create(
            text_kwargs={"node_id": node_id, "parent_id": parent_id},
            error_kwargs={
                "issue": "missing_parent",
                "source_id": parent_id,
                "target_id": node_id,
            },
        )

    @RaiserField.deco(
        ValueError,
        "Invalid link between {source_id!r} and {target_id!r}: {issue}",
        test_input=("p_1", "r_2", "partition_mismatch"),
    )
    def bad_link(
        source_id: str,  # noqa: N805
        target_id: str,
        issue: str,
        /,
        *,
        source_partition: str = "",
        target_partition: str = "",
    ) -> RaiserParams:  # noqa: N805
        return RaiserParams.create(
            text_kwargs={
                "source_id": source_id,
                "target_id": target_id,
                "issue": issue,
            },
            error_kwargs={
                "issue": issue,
                "source_id": source_id,
                "target_id": target_id,
                "source_partition": source_partition,
                "target_partition": target_partition,
            },
        )

    @RaiserField.deco(
        ValueError,
        "DAG validation failed: cycle across {count} nodes",
        test_input=(nx.DiGraph([("a", "b"), ("b", "a")]),),
    )
    def cycle(graph: nx.DiGraph, /) -> RaiserParams:  # noqa: N805
        try:
            edges = nx.find_cycle(graph)
            nodes = [edge[0] for edge in edges] + [edges[-1][1]]
        except nx.NetworkXNoCycle:
            nodes = ["Unknown Path"]

        return RaiserParams.create(
            text_kwargs={"count": graph.number_of_nodes()},
            error_kwargs={
                "issue": "cycle_detected",
                "cycle_path": nodes,
                "node_count": graph.number_of_nodes(),
            },
        )


class PromptError(ConversationError, ValueError):  # TODO:
    """Track Input Parsing and Layout Creation"""

    def __init__(self, message=None):
        # REFACTOR:
        if message is None:
            message = "Problems while processing Prompt"
        super().__init__(message)


class ResponseError(ConversationError, ValueError):  # TODO:
    """Track Output Parsing and Statistic Management"""

    def __init__(self, message=None):
        # REFACTOR:
        if message is None:
            message = "Problems while processing Response"
        super().__init__(message)


class ConversationRaiser(metaclass=RaiserMeta):
    """Raisers for prompt and response processing"""

    _error = ConversationError

    prompt = RaiserField[[str]](
        ValueError,
        "Prompt processing failed: {detail}",
        test_input=("Missing required role header",),
    )
    response = RaiserField[[str]](
        ValueError,
        "Response processing failed: {detail}",
        test_input=("Malformed JSON payload from provider",),
    )


#  LINE: -- ArborealError -- -- - -- -- - -- -- - -- -- - -- -- - -- --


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


class ArborealRaiser(metaclass=RaiserMeta):
    """Raisers for Biome, Forest, and Tree state and file tracking."""

    _error = ArborealError

    @RaiserField.deco(
        Exception,  # LATER: make other decorator
        "{arbo} state error: {issue}",
        test_input=("Detached branch reference",),
    )
    def state(
        issue: str,  # noqa:N805
        /,
        *,
        arbo: str = "Arboreal",
    ) -> RaiserParams:
        return RaiserParams.create(
            text_kwargs={"arbo": arbo, "issue": issue},
            error_kwargs={"arbo": arbo, "issue": issue},
        )

    @RaiserField.deco(
        FileNotFoundError,
        "{arbo} file is missing: {file}",
        test_input=(Path("/tmp/forest/tree.json"),),
    )
    def missing_file(
        file: Path,  # noqa:N805
        /,
        *,
        arbo: str = "Arboreal",
    ) -> RaiserParams:
        return RaiserParams.create(
            text_kwargs={"arbo": arbo, "file": file},
            error_kwargs={"arbo": arbo, "issue": "Missing", "file": str(file)},
        )

    @RaiserField.deco(
        FileExistsError,
        "{arbo} file already exists: {file}",
        test_input=(Path("/tmp/forest/tree.json"),),
    )
    def existing_file(
        file: Path,  # noqa: N805
        /,
        *,
        arbo: str = "Arboreal",
    ) -> RaiserParams:
        return RaiserParams.create(
            text_kwargs={"arbo": arbo, "file": file},
            error_kwargs={"arbo": arbo, "issue": "Exists", "file": str(file)},
        )
