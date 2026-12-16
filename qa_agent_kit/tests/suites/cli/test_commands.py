import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from qa_agent_kit.cli.main import app


@pytest.mark.parametrize("group", ["skills", "mcp", "agents"])
def test_help_and_list(cli_runner: CliRunner, group: str) -> None:
    assert cli_runner.invoke(app, [group, "--help"]).exit_code == 0
    assert cli_runner.invoke(app, [group, "list"]).exit_code == 0


def test_skill_install_and_bad_selection(cli_runner: CliRunner, project: Path) -> None:
    args = ["skills", "install", "--project", str(project), "--skill", "go-api"]
    result = cli_runner.invoke(app, args)
    assert result.exit_code == 0, result.output
    assert {p.name for p in (project / ".agents/skills").iterdir()} == {"go-api"}
    bad = cli_runner.invoke(app, [*args[:-1], "missing"])
    assert bad.exit_code == 1
    assert "Unknown skills" in bad.output
    assert "Traceback" not in bad.output


def test_mcp_command_installs_real_configuration(cli_runner: CliRunner, project: Path) -> None:
    args = ["mcp", "install", "browser", "--agent", "claude-code", "--project", str(project)]
    result = cli_runner.invoke(app, args)
    assert result.exit_code == 0, result.output
    assert (project / ".mcp.json").is_file()
    assert "unchanged" in cli_runner.invoke(app, args).output


def test_agents_init_and_dry_run(cli_runner: CliRunner, project: Path) -> None:
    args = ["agents", "init", "--language", "go", "--project", str(project)]
    result = cli_runner.invoke(app, [*args, "--dry-run"])
    assert result.exit_code == 0, result.output
    assert list(project.iterdir()) == []
    assert cli_runner.invoke(app, args).exit_code == 0
    assert (project / "AGENTS.md").is_file()


def test_agents_default_language(cli_runner: CliRunner, project: Path) -> None:
    result = cli_runner.invoke(app, ["agents", "init", "--project", str(project)])
    assert result.exit_code == 0, result.output
    text = (project / "AGENTS.md").read_text()
    assert "Project rules" in text and "## Python" in text


def test_agents_unknown_language(cli_runner: CliRunner, project: Path) -> None:
    result = cli_runner.invoke(
        app, ["agents", "init", "--language", "missing", "--project", str(project)]
    )
    assert result.exit_code == 1
    assert "Unknown language" in result.output
    assert list(project.iterdir()) == []


def test_mcp_install_requires_server(cli_runner: CliRunner, project: Path) -> None:
    result = cli_runner.invoke(app, ["mcp", "install", "--project", str(project)])
    assert result.exit_code == 2
    assert "Missing argument" in result.output
    assert list(project.iterdir()) == []


@pytest.mark.parametrize(
    ("agent", "directory"), [("gigacode", ".gigacode"), ("qwen-code", ".qwen")]
)
def test_settings_client_setup(
    cli_runner: CliRunner, project: Path, agent: str, directory: str
) -> None:
    options = ["--agent", agent, "--project", str(project)]
    skills = cli_runner.invoke(app, ["skills", "install", *options])
    assert skills.exit_code == 0, skills.output
    assert {path.name for path in (project / directory / "skills").iterdir()} == {
        "qa-review",
        "python-api",
    }

    args = ["mcp", "install", "docs", *options]
    preview = cli_runner.invoke(app, [*args, "--dry-run"])
    assert preview.exit_code == 0, preview.output
    path = project / directory / "settings.json"
    assert not path.exists()

    result = cli_runner.invoke(app, args)
    assert result.exit_code == 0, result.output
    assert json.loads(path.read_text()) == {
        "mcpServers": {
            "docs": {
                "httpUrl": "https://example.com/mcp",
                "headers": {"Authorization": "Bearer ${DOCS_TOKEN}"},
            }
        }
    }
    assert "unchanged" in cli_runner.invoke(app, args).output


@pytest.mark.parametrize(
    ("existing_file", "error"),
    [(False, "Project directory does not exist"), (True, "Expected a directory")],
    ids=["missing-project", "project-is-a-file"],
)
def test_invalid_project_path_reports_error(
    cli_runner: CliRunner, tmp_path: Path, existing_file: bool, error: str
) -> None:
    project = tmp_path / "target"
    if existing_file:
        project.write_bytes(b"user data")

    result = cli_runner.invoke(app, ["agents", "init", "--project", str(project)])

    assert result.exit_code == 1
    assert error in result.output
    if existing_file:
        assert project.read_bytes() == b"user data"
    else:
        assert not project.exists()
