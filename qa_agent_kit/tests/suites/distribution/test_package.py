import json
import subprocess
import tarfile
import tomllib
import zipfile
from pathlib import Path

import pytest

from qa_agent_kit.adapters.factory import get_adapter
from qa_agent_kit.adapters.types import AgentType
from qa_agent_kit.tests.fixtures.distribution import ROOT, InstalledPackage

CONTENT = ("skills", "mcp", "agents", "prompts")


def _source_files() -> dict[str, bytes]:
    return {
        path.relative_to(ROOT).as_posix(): path.read_bytes()
        for name in CONTENT
        for path in (ROOT / name).rglob("*")
        if path.is_file()
    }


def _run_cli(package: InstalledPackage, project: Path, args: list[str]) -> str:
    result = subprocess.run(
        [str(package.cli), *args, "--project", str(project)],
        cwd=project,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout


def test_archives_include_complete_content(distributions: dict[str, Path]) -> None:
    source = _source_files()
    with zipfile.ZipFile(distributions["wheel"]) as wheel:
        for name, content in source.items():
            assert wheel.read(f"qa_agent_kit/resources/{name}") == content, name
        assert not any(name.startswith("qa_agent_kit/tests/") for name in wheel.namelist())

    with tarfile.open(distributions["sdist"]) as sdist:
        prefix = sdist.getnames()[0].split("/", 1)[0]
        for name, content in source.items():
            stream = sdist.extractfile(f"{prefix}/{name}")
            assert stream is not None
            assert stream.read() == content, name


def test_installed_package_contains_complete_content(installed_package: InstalledPackage) -> None:
    for name, content in _source_files().items():
        assert (installed_package.resources / name).read_bytes() == content, name


@pytest.mark.parametrize("agent", list(AgentType))
@pytest.mark.parametrize("language", ["python", "go"])
def test_installed_skills(
    installed_package: InstalledPackage, project: Path, agent: AgentType, language: str
) -> None:
    adapter = get_adapter(agent)
    args = ["skills", "install", "--agent", agent, "--language", language]
    _run_cli(installed_package, project, args)
    for group in ("base", language):
        for skill in (ROOT / "skills" / group).iterdir():
            for path in skill.rglob("*"):
                if path.is_file():
                    installed = (
                        project / adapter.skills_directory / skill.name / path.relative_to(skill)
                    )
                    assert installed.read_bytes() == path.read_bytes()
    assert "unchanged" in _run_cli(installed_package, project, args)


@pytest.mark.parametrize("language", ["python", "go"])
def test_installed_instructions(
    installed_package: InstalledPackage, project: Path, language: str
) -> None:
    args = ["agents", "init", "--language", language]
    _run_cli(installed_package, project, args)
    expected = (
        "\n\n".join(
            (ROOT / "agents" / group / "AGENTS.md").read_text(encoding="utf-8").strip()
            for group in ("base", language)
        )
        + "\n"
    )
    assert (project / "AGENTS.md").read_text(encoding="utf-8") == expected
    assert "unchanged" in _run_cli(installed_package, project, args)


@pytest.mark.parametrize("agent", list(AgentType))
def test_installed_mcp(
    installed_package: InstalledPackage, project: Path, agent: AgentType
) -> None:
    adapter = get_adapter(agent)
    args = [
        "mcp",
        "install",
        "gitlab",
        "--agent",
        agent,
        "--url",
        "https://gitlab.example.com/api/v4/mcp",
    ]
    _run_cli(installed_package, project, args)
    path = project / adapter.mcp_path
    original = path.read_text(encoding="utf-8")
    document = tomllib.loads(original) if path.suffix == ".toml" else json.loads(original)
    servers = document.get("mcp_servers", document.get("mcpServers"))
    assert set(servers) == {"gitlab"}
    assert "https://gitlab.example.com/api/v4/mcp" in servers["gitlab"].values()
    assert "unchanged" in _run_cli(installed_package, project, args)
    assert path.read_text(encoding="utf-8") == original
