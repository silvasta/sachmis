"""
Define the Serializable Configuration

.
"""

from sstcore.system.boot import ConfigLoader, sst_config_loader
from sstcore.system.config import ConfigManager

from ._defaults import Defaults
from ._names import Names
from ._paths import Paths
from ._settings import Settings

__all__: list[str] = [
    "SachmisConfig",
    "config_loader",
    "Paths",
    "Settings",
    "Names",
    "Defaults",
]


type SachmisConfig = ConfigManager[Defaults, Names, Paths, Settings]


# MOVE: to sachmis.system.__init__?
def config_loader(
    # LATER: params?
) -> ConfigLoader:
    """Prepare loader function ready to setup SachmisConfig"""

    return sst_config_loader(
        settings_cls=Settings,
        paths_cls=Paths,
        project_name="sachmis",
    )
