"""
Lowest Level Helper

. _path_exists_table: TEMPORARY Fix

"""

from pathlib import Path

from rich.table import Table  # REMOVE: temporary printer fix
from sstcore.brick.color import colorize  # REMOVE: temporary printer fix


def _path_exists_table(  # REMOVE: temporary printer fix
    paths: list[Path], title=None, header="Path"
) -> Table:
    """Check if Paths Exist or Missing and render result"""
    table = Table(title=title)
    table.add_column("Status", justify="center")
    table.add_column(header, style="cyan")

    for path in paths:
        status: str = "✅" if path.exists() else ""
        table.add_row(status, colorize.path(path))

    return table
