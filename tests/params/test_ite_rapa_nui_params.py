"""Test the IteRapaNuiParams class."""

from ite_rapa_nui.params.ite_rapa_nui_params import IteRapaNuiParams
from ite_rapa_nui.params.ite_rapa_nui_params import get_ite_rapa_nui_params
from ite_rapa_nui.params.ite_rapa_nui_paths import IteRapaNuiPaths
from ite_rapa_nui.params.sample_params import SampleParams


def test_ite_rapa_nui_params_singleton() -> None:
    """Test that IteRapaNuiParams is a singleton."""
    params1 = IteRapaNuiParams()
    params2 = IteRapaNuiParams()
    assert params1 is params2
    assert get_ite_rapa_nui_params() is params1


def test_ite_rapa_nui_params_init() -> None:
    """Test initialization of IteRapaNuiParams."""
    params = IteRapaNuiParams()
    assert isinstance(params.paths, IteRapaNuiPaths)
    assert isinstance(params.sample, SampleParams)


def test_ite_rapa_nui_params_str() -> None:
    """Test string representation."""
    params = IteRapaNuiParams()
    s = str(params)
    assert "IteRapaNuiParams:" in s
    assert "IteRapaNuiPaths:" in s
    assert "SampleParams:" in s
