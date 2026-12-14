"""Test that load_env reads the .env file under the home folder, when there is one."""

import os
from pathlib import Path

import pytest

from ite_rapa_nui.params.load_env import load_env

VAR = "ITE_RAPA_NUI_TEST_LOAD_ENV"


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point the home folder at a temporary one, with the test variable unset.

    Setting then deleting the variable makes monkeypatch remove it again
    at teardown, after ``load_dotenv`` has written it to ``os.environ``.
    """
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv(VAR, "placeholder")
    monkeypatch.delenv(VAR)
    return tmp_path


def test_load_env_reads_the_cred_file(home: Path) -> None:
    """A variable in ~/cred/ite-rapa-nui/.env ends up in the environment."""
    cred_fol = home / "cred" / "ite-rapa-nui"
    cred_fol.mkdir(parents=True)
    (cred_fol / ".env").write_text(f"{VAR}=sample\n")
    load_env()
    assert os.environ[VAR] == "sample"


def test_load_env_without_a_cred_file(home: Path) -> None:
    """With no .env file, load_env changes nothing and does not fail."""
    load_env()
    assert VAR not in os.environ
