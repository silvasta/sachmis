from pydantic import BaseModel
from sstcore.utils.view.mixin.log import PydanticDataMixin
from sstcore.contract.cli import CliDTO, PanelDTO
from dataclasses import dataclass
import io


# The Problem

# draw() uses matplotlib to render graphs inside a window context (plt.show()). This is a blocking, non-serializable, side-effect-heavy UI action that breaks in CLI automated execution, remote SSH systems, or structured logging loops.

# The Solution: The Image Render Pipeline Pattern

# Instead of direct blocking execution within your model layer, decouple the rendering output. Let the graph generator return the plot data as an artifact (bytes, binary streams, or temporary file paths) and register a specialized ImageDTO / PlotDTO to let the terminal layer handle display.


# # Execution Pipeline inside your DataOperator or Application Core
# def execute_dag_pipeline(dag: BipartiteDAG, emitter: Emitter) -> None:
#     # 1. Standard structured logging (recursive dict generation)
#     emitter.view(event="DAG_LOG", sender="DataOperator", target=dag)
#
#     # 2. Output rich image to configured terminals / storage locations
#     plot_dto = dag.render_plot()
#     emitter(event="DAG_PLOT_RENDER", sender="DataOperator", cli=plot_dto)


@dataclass(kw_only=True)
class PlotDTO(CliDTO):
    """Encapsulates image metadata and raw binary contents."""

    image_bytes: bytes
    format: str = "png"
    caption: str | None = None


class BipartiteDAG(PydanticDataMixin, BaseModel):
    # ... fields ...

    nodes: str
    edges: str

    def render_plot(self, use_graphviz: bool = False) -> PlotDTO:
        """Renders DAG and returns structured PlotDTO to avoid block execution."""
        import matplotlib.pyplot as plt

        # Define and draw the plot
        fig, ax = plt.subplots(figsize=(10, 8))

        # ... your layout routing engine here ...

        # Export internal drawing to byte memory stream
        buf = io.BytesIO()
        plt.savefig(buf, format="png", bbox_inches="tight")
        plt.close(fig)
        buf.seek(0)

        return PlotDTO(
            image_bytes=buf.read(),
            caption=f"Bipartite DAG with {len(self.nodes)} elements",
        )

    def __cli__(self) -> CliDTO:
        """Generates fallback text layout for general console output."""
        return PanelDTO(
            text=f"DAG: {len(self.nodes)} Nodes, {len(self.edges)} Edges.",
            title="BipartiteDAG State Info",
        )
