import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from qa_agent_kit.cli.main import app
from qa_agent_kit.models.languages import Language
from qa_agent_kit.models.skills.names import SkillName
from qa_agent_kit.services.skills.catalog import SKILLS


@pytest.mark.parametrize("group", ["skills", "mcp", "agents"])
def test_help_and_list(cli_runner: CliRunner, group: str) -> None:
    assert cli_runner.invoke(app, [group, "--help"]).exit_code == 0
    assert cli_runner.invoke(app, [group, "list"]).exit_code == 0


def test_skill_install_and_bad_selection(cli_runner: CliRunner, project: Path) -> None:
    args = ["skills", "install", "--project", str(project), "--skill", "go-write-api-tests"]
    result = cli_runner.invoke(app, args)
    assert result.exit_code == 0, result.output
    assert {p.name for p in (project / ".agents/skills").iterdir()} == {"go-write-api-tests"}
    bad = cli_runner.invoke(app, [*args[:-1], "missing"])
    assert bad.exit_code == 1
    assert "Unknown skills" in bad.output
    assert "Traceback" not in bad.output


def test_mcp_command_installs_real_configuration(cli_runner: CliRunner, project: Path) -> None:
    args = ["mcp", "install", "playwright", "--agent", "claude-code", "--project", str(project)]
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


def test_all_skills_use_only_registered_names(
    cli_runner: CliRunner, catalog: Path, project: Path
) -> None:
    extra = catalog / "skills/rust/rust-tests"
    extra.mkdir(parents=True)
    (extra / "SKILL.md").write_text("Unregistered")
    args = ["skills", "install", "--language", "all", "--project", str(project)]
    result = cli_runner.invoke(app, args)
    assert result.exit_code == 0, result.output
    assert {p.name for p in (project / ".agents/skills").iterdir()} == set(SkillName)


def test_individual_names_can_span_groups(cli_runner: CliRunner, project: Path) -> None:
    args = ["skills", "install", "--project", str(project)]
    names = ["go-setup-axiom", "python-write-ui-tests", "go-setup-axiom"]
    for name in names:
        args.extend(["--skill", name])

    result = cli_runner.invoke(app, args)
    assert result.exit_code == 0, result.output
    assert result.output.count("created") == 2
    assert {p.name for p in (project / ".agents/skills").iterdir()} == set(names)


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
        *SKILLS[Language.BASE],
        *SKILLS[Language.PYTHON],
    }

    args = ["mcp", "install", "context7", *options]
    preview = cli_runner.invoke(app, [*args, "--dry-run"])
    assert preview.exit_code == 0, preview.output
    path = project / directory / "settings.json"
    assert not path.exists()

    result = cli_runner.invoke(app, args)
    assert result.exit_code == 0, result.output
    assert json.loads(path.read_text()) == {
        "mcpServers": {
            "context7": {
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


@pytest.mark.parametrize(
    "endpoint",
    [
        "https://reader:SYNTHETIC@example.com/mcp",
        "https://example.com:70000/mcp",
        "https://example.com:bad/mcp",
        "https://example.com:/mcp",
        "https://example.com/mcp#fragment",
        "https://bad host/mcp",
        "https://%/api",
        "https://example.com|foo/api",
        "https://example.com/mcp?access_token=SYNTHETIC",
        "https://example.com/mcp?private_token=SYNTHETIC",
        "https://example.com/mcp?PRIVATE-TOKEN=SYNTHETIC",
        "https://example.com/mcp?workspace=demo&job_token=SYNTHETIC",
        "https://example.com/mcp?client%5Fsecret=SYNTHETIC",
        "https://example.com/mcp?Authorization=SYNTHETIC",
        "https://example.com/mcp?accessToken=SYNTHETIC",
        "https://example.com/mcp?api_token=SYNTHETIC",
        "https://example.com/mcp?bearer_token=SYNTHETIC",
        "https://example.com/mcp?X-Amz-Signature=SYNTHETIC",
        "https://example.com/mcp?sig=SYNTHETIC",
    ],
)
def test_endpoint_errors_do_not_disclose_input(
    cli_runner: CliRunner, project: Path, endpoint: str
) -> None:
    result = cli_runner.invoke(
        app, ["mcp", "install", "gitlab", "--url", endpoint, "--project", str(project)]
    )
    assert result.exit_code == 1
    assert "Invalid endpoint" in result.output
    assert "SYNTHETIC" not in result.output
    assert endpoint not in result.output
    assert not list(project.iterdir())


@pytest.mark.parametrize(
    "args,error",
    [
        (["skills", "install", "--language", "pyhton"], "Unknown language"),
        (["agents", "init", "--language", "all"], "Unknown language"),
        (["agents", "init", "--language", "missing"], "Unknown language"),
        (["agents", "init", "--language", "../../README.md"], "Unknown language"),
        (["mcp", "install", "missing"], "Unknown MCP server"),
        (["mcp", "install", "../README.md"], "Unknown MCP server"),
        (["mcp", "install", ""], "Unknown MCP server"),
    ],
)
def test_invalid_catalog_selection(
    cli_runner: CliRunner, project: Path, args: list[str], error: str
) -> None:
    result = cli_runner.invoke(app, [*args, "--project", str(project)])
    assert result.exit_code == 1
    assert error in result.output
    assert not list(project.iterdir())


def test_unregistered_instructions_cannot_be_selected(
    cli_runner: CliRunner, project: Path, catalog: Path
) -> None:
    extra = catalog / "agents/rust"
    extra.mkdir()
    (extra / "AGENTS.md").write_text("Unregistered")
    result = cli_runner.invoke(
        app, ["agents", "init", "--language", "rust", "--project", str(project)]
    )
    assert result.exit_code == 1
    assert "Unknown language" in result.output
    assert not list(project.iterdir())


def test_duplicate_inline_table_key_reports_cli_error(cli_runner: CliRunner, project: Path) -> None:
    path = project / ".codex/config.toml"
    path.parent.mkdir()
    original = b'mcp_servers = { old = { command = "one", command = "two" } }\n'
    path.write_bytes(original)

    result = cli_runner.invoke(app, ["mcp", "install", "playwright", "--project", str(project)])

    assert result.exit_code == 1
    assert "Cannot read Codex configuration" in result.output
    assert "Traceback" not in result.output
    assert path.read_bytes() == original


def test_instance_url_preserves_noncredential_query(cli_runner: CliRunner, project: Path) -> None:
    endpoint = "https://example.com/mcp?workspace=demo&mode=read"
    args = ["mcp", "install", "gitlab", "--url", endpoint, "--project", str(project)]
    result = cli_runner.invoke(app, args)

    assert result.exit_code == 0, result.output
    assert endpoint in (project / ".codex/config.toml").read_text(encoding="utf-8")


def test_unresolvable_home_reports_cli_error(
    cli_runner: CliRunner, monkeypatch: pytest.MonkeyPatch
) -> None:
    def unknown_home(path: Path) -> Path:
        raise RuntimeError("Could not determine home directory.")

    monkeypatch.setattr(Path, "expanduser", unknown_home)
    result = cli_runner.invoke(app, ["agents", "init", "--project", "~unknown", "--dry-run"])

    assert result.exit_code == 1
    assert "Cannot resolve project directory" in result.output


@pytest.mark.parametrize("dry_run", [False, True], ids=["install", "dry-run"])
@pytest.mark.parametrize(
    ("command", "manifest"),
    [
        (["skills", "install"], "skills/python/python-write-ui-tests/skill.yaml"),
        (["agents", "init"], "agents/base/agents.yaml"),
        (["agents", "init"], "agents/python/agents.yaml"),
        (["agents", "init", "--language", "go"], "agents/go/agents.yaml"),
    ],
)
def test_missing_manifest_stops_installation(
    cli_runner: CliRunner,
    catalog: Path,
    project: Path,
    command: list[str],
    manifest: str,
    dry_run: bool,
) -> None:
    path = catalog / manifest
    path.unlink()
    args = [*command, "--project", str(project)]
    if dry_run:
        args.append("--dry-run")

    result = cli_runner.invoke(app, args)

    assert result.exit_code == 1, result.output
    assert str(path) in result.output
    assert "Traceback" not in result.output
    assert not list(project.iterdir())


@pytest.mark.parametrize(
    ("args", "hint"),
    [
        (["skills", "install", "--skill", "unknown"], "skills list"),
        (["mcp", "install", "unknown"], "mcp list"),
    ],
)
def test_unknown_name_suggests_the_matching_list_command(
    cli_runner: CliRunner, args: list[str], hint: str
) -> None:
    result = cli_runner.invoke(app, args)

    assert result.exit_code == 1
    assert hint in result.output
