"""
Launch Biome Level Operations

-
"""

__all__: list[str] = [
    "app",
]


from sstcore import SafeTyper
from typer import Context

from ...cli import _args as args
from .executor import BiomeOperator

app = SafeTyper(
    name="biome",
    help="Biome - Home of Every Forest",
)


@app.command()
def setup(ctx: Context, name: args.Name = ""):
    """Create new Biome with global data structure"""
    BiomeOperator(ctx.obj["system"]).create(name)


@app.command()
def select(ctx: Context):
    """Show all Biome Files and select active Biome"""
    BiomeOperator(ctx.obj["system"]).select()


@app.command()
def show(ctx: Context):
    """Show all Biomes and active Biome"""
    BiomeOperator(ctx.obj["system"]).select()


@app.command("stat")
def arboreal_statistic(ctx: Context):
    """Show statistics of active Biome"""
    BiomeOperator(ctx.obj["system"]).stat()


if __name__ == "__main__":
    app()
