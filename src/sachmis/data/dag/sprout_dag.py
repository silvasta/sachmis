from sachmis.exceptions import TreeGraphError

__all__: list[str] = [
    "BipartiteDAG",
    "SproutNode",
    "SproutEdge",
    "SproutDAG",
]

from collections import defaultdict
from collections.abc import Callable
from typing import Literal, Self

import networkx as nx
from pydantic import Field, PrivateAttr, model_validator
from sstcore.contract.log import LogDTO
from sstcore.utils.color import ColorBox

from ...config.models import ModelFamily
from ..conversation import Conversation, Prompt, Response
from .base import BipartiteDAG
from .elements import PromptNode, ResponseNode, SproutEdge, SproutNode


class SproutDAG(BipartiteDAG):
    nodes: list[SproutNode] = Field(default_factory=list)
    edges: list[SproutEdge] = Field(default_factory=list)

    _by_uuid: dict[str, SproutNode] = PrivateAttr(default_factory=dict)
    _by_sprout: dict[int, list[SproutNode]] = PrivateAttr(
        default_factory=lambda: defaultdict(list)
    )
    _by_model: dict[str, list[ResponseNode]] = PrivateAttr(
        default_factory=lambda: defaultdict(list)
    )

    @model_validator(mode="after")
    def build_indexes(self) -> Self:
        self._by_uuid.clear()
        self._by_sprout.clear()
        self._by_model.clear()

        for node in self.nodes:
            self._by_uuid[node.uuid] = node
            self._by_sprout[node.sprout_id].append(node)
            if isinstance(node, ResponseNode):
                self._by_model[node.response.model].append(node)

        return self

    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --
    ### Queries
    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --

    def get_roots(self) -> list[SproutNode]:
        """Find Root Nodes by deg_in=0"""
        return [n for n in self.nodes if self.graph.in_degree(n.uuid) == 0]

    def get_leaves(self) -> list[SproutNode]:
        """Find Leaf Nodes by deg_out=0"""
        return [n for n in self.nodes if self.graph.out_degree(n.uuid) == 0]

    def get_sprout_group(self, sprout_id: int) -> list[SproutNode]:
        """Find all Sprouts (1 Prompt, 1+ Responses) by ID"""
        return self._by_sprout.get(sprout_id, [])

    def get_ancestors(
        self, uuid: str, partition: Literal["P", "R"] | None = None
    ) -> list[SproutNode]:
        """Get ancestors uuids from NxGraph and filter Nodes"""
        if uuid not in self.graph:
            return []
        valid_partitions: set = {partition} if partition else {"P", "R"}

        nodes: list[SproutNode] = [
            ancestor
            for ancestor_uuid in nx.ancestors(self.graph, uuid)
            if (ancestor := self._by_uuid.get(ancestor_uuid)) is not None
            if ancestor.partition in valid_partitions
        ]
        return sorted(nodes, key=lambda n: n.sprout_id)

    def get_lineage(self, leaf_uuid: str) -> list[Conversation]:
        """Reconstruct the direct Path from the Root down to the Leaf"""
        if leaf_uuid not in self.graph:
            return []

        ancestors: set[str] = nx.ancestors(self.graph, leaf_uuid)
        subgraph_nodes: set[str] = ancestors | {leaf_uuid}
        subgraph = self.graph.subgraph(subgraph_nodes)

        # Topological sort strictly guarantees root-to-leaf chronological ordering
        try:
            ordered_uuids = list(nx.topological_sort(subgraph))
        except nx.NetworkXError:
            return []
        return [
            self._by_uuid[uid]._data
            for uid in ordered_uuids
            if uid in self._by_uuid
        ]

    def filter_nodes(
        self,
        partition: Literal["P", "R"] | None = None,
        model: str | None = None,
        min_sprout_id: int = 0,
        predicate: Callable[[SproutNode], bool] | None = None,
    ) -> list[SproutNode]:
        """Apply custom set of filters to internal Nodes"""
        return [
            node
            for node in self.nodes
            if (partition is None or node.partition == partition)
            if (model is None or node.model == model)
            if node.sprout_id >= min_sprout_id
            if (predicate is None or predicate(node))
        ]

    def _attach_response(self, parent_uuid: str, response: Response) -> Self:
        """Attach a Response node to an existing Prompt node (P -> R)"""
        if parent_uuid not in self._by_uuid:
            msg = f"Parent node '{parent_uuid}' not found in DAG."

            # Unpack the log metrics directly so they sit flat in the kwargs
            dag_metrics = self.__log__().metrics
            raise TreeGraphError(
                message=msg,
                issue_type="missing_parent",
                target_uuid=parent_uuid,
                **dag_metrics,
            )

        node: ResponseNode = ResponseNode.from_response(response)
        parent: SproutNode = self._by_uuid[parent_uuid]

        if parent.partition != "P":
            msg = (
                f"Cannot connect {parent.partition} -> {node.partition}. "
                "Responses must attach to a Prompt node (P -> R)."
            )
            raise TreeGraphError(
                message=msg,
                issue_type="intra_partition_edge",
                source_id=parent.uuid,
                target_id=node.uuid,
                source_partition=parent.partition,
                target_partition=node.partition,
                **self.__log__().metrics,
            )

        if node.uuid in self._by_uuid:
            return self  # idempotent

        edge = SproutEdge(source=parent_uuid, target=node.uuid)
        return self._rebuild(
            nodes=[*self.nodes, node], edges=[*self.edges, edge]
        )

    def _rebuild(
        self, nodes: list[SproutNode], edges: list[SproutEdge]
    ) -> Self:
        """Single chokepoint: bipartite + DAG validation + index rebuild."""
        return type(self).model_validate({"nodes": nodes, "edges": edges})

    def find_previous_model_response_from_sprout(
        self, model: str, sprout_id: int
    ) -> ResponseNode | None:
        """Find the single Model of this type in the Sprout group"""
        for node in self.get_sprout_group(sprout_id):
            if isinstance(node, ResponseNode):
                if node.response.model == model:
                    return node

    def copy_subtree(self, root_node_id: str) -> SproutDAG:
        """Extract the target Node and ALL of its descendants"""
        if root_node_id not in self._graph:
            raise TreeGraphError(
                message=f"Root '{root_node_id}' not found in DAG",
                issue_type="missing_parent",
                target_uuid=root_node_id,
                **self.__log__().metrics,
            )

        descendants = nx.descendants(self._graph, root_node_id)
        nodes_to_keep: set[str] = {root_node_id}.union(descendants)

        sub_nodes: list[SproutNode] = [
            node for node in self.nodes if node.uuid in nodes_to_keep
        ]
        sub_edges: list[SproutEdge] = [
            edge
            for edge in self.edges
            if edge.source in nodes_to_keep and edge.target in nodes_to_keep
        ]
        return self._rebuild(nodes=sub_nodes, edges=sub_edges)

    def attach_sprout(
        self, parent_id: str, sprout_dag: SproutDAG
    ) -> SproutDAG:
        """Connect sub-DAG to this Graph and get unified SproutDAG"""

        if not self.find_node(parent_id):
            raise TreeGraphError(
                message="Parent Node Missing in DAG",
                issue_type="missing_parent",
                target_uuid=parent_id,
                **self.__log__().metrics,
            )

        if not (sprout_roots := sprout_dag.get_roots()):
            raise TreeGraphError(
                message="Invalid sprout: No root node detected.",
                issue_type="missing_parent",
                target_uuid=parent_id,
                **self.__log__().metrics,
            )

        new_nodes: dict[str, SproutNode] = {
            node.uuid: node for node in self.nodes
        }
        for node in sprout_dag.nodes:
            new_nodes[node.uuid] = node

        new_edges: set[tuple[str, str]] = {
            (edge.source, edge.target) for edge in self.edges
        }
        for edge in sprout_dag.edges:
            new_edges.add((edge.source, edge.target))

        for root in sprout_roots:
            new_edges.add((parent_id, root.uuid))

        return self._rebuild(
            nodes=list(new_nodes.values()),
            edges=[SproutEdge(source=s, target=t) for s, t in new_edges],
        )

    def attach_leaf(self, target_uuid: str, new_node: SproutNode) -> SproutDAG:
        """Attach a single new leaf node to an existing target node"""

        if new_node.uuid in self._by_uuid:
            return self

        if not (parent := self.find_node(target_uuid)):
            raise TreeGraphError(
                message=f"Target parent node '{target_uuid}' not found in DAG",
                issue_type="missing_parent",
                target_uuid=target_uuid,
                **self.__log__().metrics,
            )
        if parent.partition == new_node.partition:
            msg = (
                f"Cannot connect {parent.partition} -> {new_node.partition}. "
                "Edges must alternate between Prompt and Response."
            )
            raise TreeGraphError(
                message=msg,
                issue_type="intra_partition_edge",
                source_id=parent.uuid,
                target_id=new_node.uuid,
                source_partition=parent.partition,
                target_partition=new_node.partition,
                **self.__log__().metrics,
            )

        new_edge = SproutEdge(source=parent.uuid, target=new_node.uuid)

        return self._rebuild(
            nodes=[*self.nodes, new_node],
            edges=[*self.edges, new_edge],
        )

    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --
    ### X
    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --

    def find_node(self, uuid: str) -> SproutNode | None:
        return self._by_uuid.get(uuid)

    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --
    ### Representation
    ### -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- -- - -- -- --

    @classmethod
    def init(cls, prompt: Prompt) -> Self:
        return cls(nodes=[PromptNode.from_prompt(prompt)])

    @property
    def response_nodes(self) -> list[ResponseNode]:
        return [n for n in self.nodes if isinstance(n, ResponseNode)]

    @property
    def prompt_nodes(self) -> list[PromptNode]:
        return [n for n in self.nodes if isinstance(n, PromptNode)]

    @property
    def responses(self) -> list[Response]:
        return [n.response for n in self.response_nodes]

    @property
    def prompts(self) -> list[Prompt]:
        return [n.prompt for n in self.prompt_nodes]

    @property
    def n_prompts(self) -> int:
        return len(self.prompts)

    @property
    def n_responses(self) -> int:
        return len(self.responses)

    def __str__(self):
        name: str = type(self).__name__
        prompts = f"{self.n_prompts} Prompts"
        responses = f"{self.n_responses} Responses"
        return f"{name}[{prompts}, {responses}]"

    def __rich__(self) -> str:
        c: ColorBox = ColorBox.bold()
        name: str = c.magenta(self.__class__.__name__)
        prompts = f"{self.n_prompts} {c.cyan('Prompts')}"
        responses = f"{self.n_responses} {c.r('Responses')}"
        return c.white(f"{name}[{prompts}, {responses}]")

    def __log__(self) -> LogDTO:
        """Lightweight structural summary. Use full model_dump only in DEBUG."""
        metrics = {
            "n_prompts": self.n_prompts,
            "n_responses": self.n_responses,
            "n_sprouts": len({n.sprout_id for n in self.nodes}),
            "max_depth": max(self._compute_levels().values(), default=0),
            "branching_factor": self._compute_branching_factor(),
            "models_used": sorted({r.model for r in self.responses}),
            "leaf_count": len(self.get_leaves()),
            "is_valid": nx.is_directed_acyclic_graph(self.graph),
        }
        return LogDTO(
            message=str(self),
            level="INFO",
            metrics=metrics,
        )

    def _compute_branching_factor(self) -> float:
        if not self.graph.edges():
            return 0.0
        return len(self.graph.edges()) / len(self.graph.nodes())
