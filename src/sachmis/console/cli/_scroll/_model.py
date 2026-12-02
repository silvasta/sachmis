"""
Display the MODEL//OOOOR//AGENT???

.

"""

__all__: list[str] = [
    "conversation_transition_result",
    "model_previous_id",
    "model_table",
]


from itertools import cycle

from rich.table import Table
from sstcore import printer
from sstcore.brick.color.box import Colors

from ....core.agent import Agent
from ....port.model import Model

c = Colors()


def conversation_transition_result(  # MOVE: where?
    prompt: str, response: str, result: bool, from_prompt: bool
):
    source = f"Prompt {c.a(prompt)}"
    target = f"Response {c.p(response)}"

    if not from_prompt:
        target, source = source, target

    text = f"{source} --> {target}"

    if result:
        printer.success(text)
    else:
        printer.danger(text)


def model_previous_id(
    models: list[Agent],
    header: str = "Previous ID Table",
    show_header=True,
    title=None,
):
    """Load base paths from file, check existence, print result"""

    printer.title(header)
    table = Table(
        title=title,
        show_header=show_header,
        expand=True,
        border_style="cyan",
    )
    table.add_column("Status", justify="center")
    table.add_column("Agent")

    for model in models:
        status: str = c.g("✅") if model.has_previous_id else c.r("")
        table.add_row(status, model.model.__rich__())

    printer(table)


def model_table(
    selection: list[Model] | None = None,  # CHECK: Model/Agent/Dispatch?
    header: str = "Table with all Active Agents",
    show_header=True,
    title=None,
):
    """Load base paths from file, check existence, print result"""

    displayed_models: list[Model] = selection or []  # NEXT:or models.family()

    printer.title(header)  # TODO: Table DTO
    table = Table(
        title=title,
        show_header=show_header,
        expand=True,
        border_style="cyan",
    )
    table.add_column("Unique")
    table.add_column("Name")
    table.add_column("API Request Alias")

    colors: list[str] = ["cyan", "magenta", "yellow", "green", "white"]

    for model, color in zip(displayed_models, cycle(colors), strict=False):
        table.add_row(f"{model}", f"{model!r}", model.api_name, style=color)

    printer(table)
