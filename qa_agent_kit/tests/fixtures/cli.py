from pathlib import Path

import pytest
from typer.testing import CliRunner

from qa_agent_kit import config


@pytest.fixture
def cli_runner(catalog: Path, monkeypatch: pytest.MonkeyPatch) -> CliRunner:
    monkeypatch.setattr(config, "CONTENT_ROOT", catalog)
    return CliRunner()
