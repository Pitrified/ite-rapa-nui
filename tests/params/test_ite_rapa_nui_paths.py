"""Test the ite_rapa_nui paths."""

import tomllib

from ite_rapa_nui.params.ite_rapa_nui_params import get_ite_rapa_nui_paths


def test_ite_rapa_nui_paths() -> None:
    """Test the ite_rapa_nui paths.

    The root is checked by the pyproject.toml it holds, not by its folder name:
    a clone can be named anything, and a worktree checkout is named
    ``<repo>-<suffix>``.
    """
    ite_rapa_nui_paths = get_ite_rapa_nui_paths()
    assert ite_rapa_nui_paths.src_fol.name == "ite_rapa_nui"
    pyproject_path = ite_rapa_nui_paths.root_fol / "pyproject.toml"
    pyproject = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    assert pyproject["project"]["name"] == "ite-rapa-nui"
    assert ite_rapa_nui_paths.data_fol.name == "data"
