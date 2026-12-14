"""IteRapaNui project params.

Parameters are actual value of the config.

The class is a singleton, so it can be accessed from anywhere in the code.

There is a parameter regarding the environment type (stage and location), which
is used to load different paths and other parameters based on the environment.
"""

from loguru import logger as lg

from ite_rapa_nui.metaclasses.singleton import Singleton
from ite_rapa_nui.params.env_type import EnvType
from ite_rapa_nui.params.ite_rapa_nui_paths import IteRapaNuiPaths
from ite_rapa_nui.params.sample_params import SampleParams
from ite_rapa_nui.params.webapp import WebappParams


class IteRapaNuiParams(metaclass=Singleton):
    """IteRapaNui project parameters."""

    def __init__(self) -> None:
        """Load the IteRapaNui params."""
        lg.info("Loading IteRapaNui params")
        self.set_env_type()

    def set_env_type(self, env_type: EnvType | None = None) -> None:
        """Set the environment type.

        Args:
            env_type (EnvType | None): The environment type.
                If None, it will be set from the environment variables.
                Defaults to None.
        """
        if env_type is not None:
            self.env_type = env_type
        else:
            self.env_type = EnvType.from_env_var()
        self.load_config()

    def load_config(self) -> None:
        """Load the ite_rapa_nui configuration."""
        self.paths = IteRapaNuiPaths(env_type=self.env_type)
        self.sample = SampleParams()
        self.webapp = WebappParams(
            stage=self.env_type.stage,
            location=self.env_type.location,
        )

    def __str__(self) -> str:
        """Return the string representation of the object."""
        s = "IteRapaNuiParams:"
        s += f"\n{self.paths}"
        s += f"\n{self.sample}"
        s += f"\n{self.webapp}"
        return s

    def __repr__(self) -> str:
        """Return the string representation of the object."""
        return str(self)


def get_ite_rapa_nui_params() -> IteRapaNuiParams:
    """Get the ite_rapa_nui params."""
    return IteRapaNuiParams()


def get_ite_rapa_nui_paths() -> IteRapaNuiPaths:
    """Get the ite_rapa_nui paths."""
    return get_ite_rapa_nui_params().paths


def get_webapp_params() -> WebappParams:
    """Get the webapp params."""
    return get_ite_rapa_nui_params().webapp
