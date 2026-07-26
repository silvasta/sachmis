# MOVE: tests/data/dag/factories.py
import networkx as nx

from ..conversation import Prompt, Response
from .sprout_dag import SproutDAG


def make_prompt(*, uid: str, sprout_id: int, **kwargs) -> Prompt:
    """minimal Prompt with unique_id, sprout_id"""
    raise NotImplementedError


def make_response(
    *, uid: str, sprout_id: int, model: str, **kwargs
) -> Response:
    raise NotImplementedError


def linear_conversation(n_turns: int = 3, model: str = "gpt") -> SproutDAG:
    """P0→R0→P1→R1→... single spine."""
    raise NotImplementedError


def branched_sprout() -> SproutDAG:
    """One prompt, two model responses (FORWARD-style)."""
    raise NotImplementedError


def assert_sprout_invariants(dag: SproutDAG) -> None:
    g = dag.graph
    assert nx.is_directed_acyclic_graph(g)
    assert len(dag._by_uuid) == len(dag.nodes)

    for e in dag.edges:
        sp = dag._by_uuid[e.source].partition
        tp = dag._by_uuid[e.target].partition
        assert sp != tp, f"non-bipartite edge {e}"
        # Stronger conversation rule: only P→R in your model
        assert (sp, tp) == ("P", "R"), f"expected P→R, got {sp}→{tp}"

    for nid, node in dag._by_uuid.items():
        assert nid in g
        assert node.uuid == nid

    # index coherence
    for sid, group in dag._by_sprout.items():
        assert all(n.sprout_id == sid for n in group)


def test_attach_response_idempotent(dag_linear):
    parent = dag_linear.prompt_nodes[-1].uuid
    r = make_response(uid="r_new", sprout_id=99, model="gpt")
    once = dag_linear.attach_response(parent, r)
    twice = once.attach_response(parent, r)
    assert once.model_dump() == twice.model_dump()


def test_attach_does_not_mutate_original(dag_linear):
    before = dag_linear.model_dump()
    _ = dag_linear.attach_response(...)
    assert dag_linear.model_dump() == before


# runtime test
#   → build fixture DAG (or load golden JSON)
#   → run one pipeline stage (attach / extract / select leaf)
#   → assert_sprout_invariants(result)
#   → assert LogDTO.metrics keys / monotonic n_responses
#   → assert lineage lengths and model labels
# def test_dag_scenario():
#     dag = SproutDAG.init(initial_prompt)
#
#     # Test immutable chain
#     dag2 = dag.attach_leaf(prompt2.unique_id, response1_node)
#     dag3 = dag2.attach_leaf(response1.unique_id, prompt3_node)
#
#     assert dag is not dag2  # true immutability
#     assert len(dag.nodes) == 1
#     assert len(dag2.nodes) == 2
#
#     assert dag3.get_lineage(prompt3.unique_id)
#     assert dag3.filter_nodes(model="claude-3.5-sonnet")
#
#     # Error path testing
#     with pytest.raises(TreeGraphError) as exc_info:
#         dag.attach_leaf("nonexistent", new_node)
#     assert exc_info.value.issue == "missing_parent"
