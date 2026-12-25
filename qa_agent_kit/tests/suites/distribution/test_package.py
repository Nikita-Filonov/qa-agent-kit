import json
import subprocess
import sys
import tarfile
import tomllib
import zipfile
from pathlib import Path

import pytest

from qa_agent_kit.adapters.factory import get_adapter
from qa_agent_kit.models.agents import AgentType
from qa_agent_kit.models.languages import Language
from qa_agent_kit.models.skills.names import SkillName
from qa_agent_kit.services.agents.service import AgentsService
from qa_agent_kit.services.skills.builder import SkillBuilder
from qa_agent_kit.services.skills.service import SkillsService
from qa_agent_kit.services.skills.sources import is_excluded
from qa_agent_kit.tests.files import directory_files
from qa_agent_kit.tests.fixtures.distribution import (
    PRIVATE_FILES,
    ROOT,
    InstalledPackage,
    install_package,
)
from qa_agent_kit.tests.markdown import assert_local_links

CONTENT = ("skills", "standards", "examples", "mcp", "agents", "prompts")


def _resources() -> dict[str, bytes]:
    # Use the checkout as the oracle, independently of both the builder and Hatchling.
    if (ROOT / ".git").exists():
        paths = (
            subprocess.check_output(
                [
                    "git",
                    "ls-files",
                    "-z",
                    "--cached",
                    "--others",
                    "--exclude-standard",
                    "--",
                    *CONTENT,
                ],
                cwd=ROOT,
            )
            .decode()
            .split("\0")
        )
        return {
            name: (ROOT / name).read_bytes() for name in paths if name and (ROOT / name).is_file()
        }

    return {
        path.relative_to(ROOT).as_posix(): path.read_bytes()
        for name in CONTENT
        for path in (ROOT / name).rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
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


def test_archives_respect_installer_exclusions(distributions: dict[str, Path]) -> None:
    # A checkout can itself contain generated output or private files.
    with zipfile.ZipFile(distributions["wheel"]) as wheel:
        assert not [name for name in wheel.namelist() if is_excluded(Path(name))]

    with tarfile.open(distributions["sdist"]) as sdist:
        assert not [name for name in sdist.getnames() if is_excluded(Path(name))]


def test_archives_include_complete_content(distributions: dict[str, Path]) -> None:
    resources = _resources()

    with zipfile.ZipFile(distributions["wheel"]) as wheel:
        prefix = "qa_agent_kit/resources/"
        assert {
            name.removeprefix(prefix): wheel.read(name)
            for name in wheel.namelist()
            if name.startswith(prefix) and not name.endswith("/")
        } == resources
        assert not any(
            name.startswith(("qa_agent_kit/tests/", "evals/")) for name in wheel.namelist()
        )

    with tarfile.open(distributions["sdist"]) as sdist:
        prefix = sdist.getnames()[0].split("/", 1)[0]
        archived = {
            member.name.removeprefix(f"{prefix}/")
            for member in sdist.getmembers()
            if member.isfile() and member.name.split("/")[1] in CONTENT
        }
        assert archived == set(resources)

        for name, content in resources.items():
            stream = sdist.extractfile(f"{prefix}/{name}")
            assert stream is not None
            assert stream.read() == content, name


def test_installed_package_contains_complete_content(
    installed_package: InstalledPackage, project: Path
) -> None:
    installed = directory_files(installed_package.resources)
    assert {
        path.as_posix(): content
        for path, content in installed.items()
        if "__pycache__" not in path.parts
    } == _resources()

    args = ["skills", "install", "--skill", "qa-review-tests"]
    _run_cli(installed_package, project, args)
    workflow = project / ".agents/skills/qa-review-tests/SKILL.md"
    assert workflow.read_bytes() == (ROOT / "skills/base/qa-review-tests/SKILL.md").read_bytes()


@pytest.mark.parametrize("agent", list(AgentType))
@pytest.mark.parametrize("language", [Language.PYTHON, Language.GO])
@pytest.mark.distribution
def test_installed_skills(
    installed_package: InstalledPackage, project: Path, agent: AgentType, language: Language
) -> None:
    adapter = get_adapter(agent)
    args = ["skills", "install", "--agent", agent, "--language", language]
    _run_cli(installed_package, project, args)
    builder = SkillBuilder(ROOT)
    skills = SkillsService(ROOT).list_skills(groups=language.groups)
    assert {p.name for p in (project / adapter.skills_directory).iterdir()} == {
        s.name for s in skills
    }
    for skill in skills:
        installed = project / adapter.skills_directory / skill.name
        assert directory_files(installed) == builder.build(skill)
    assert "unchanged" in _run_cli(installed_package, project, args)


@pytest.mark.parametrize("language", list(Language))
@pytest.mark.distribution
def test_installed_instructions(
    installed_package: InstalledPackage, project: Path, tmp_path: Path, language: Language
) -> None:
    local = AgentsService(ROOT).init(tmp_path, language)
    args = ["agents", "init", "--language", language]

    preview = _run_cli(installed_package, project, [*args, "--dry-run"])
    assert "dry-run: created" in preview
    assert not list(project.iterdir())

    _run_cli(installed_package, project, args)

    assert (project / "AGENTS.md").read_bytes() == local.path.read_bytes()
    assert "unchanged" in _run_cli(installed_package, project, args)


@pytest.mark.parametrize("agent", list(AgentType))
@pytest.mark.distribution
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
    assert isinstance(servers, dict)
    assert set(servers) == {"gitlab"}
    assert "https://gitlab.example.com/api/v4/mcp" in servers["gitlab"].values()
    assert "unchanged" in _run_cli(installed_package, project, args)
    assert path.read_text(encoding="utf-8") == original


@pytest.mark.distribution
def test_archives_exclude_private_files(sample_distributions: dict[str, Path]) -> None:
    with tarfile.open(sample_distributions["sdist"]) as sdist:
        names = sdist.getnames()

    with zipfile.ZipFile(sample_distributions["wheel"]) as wheel:
        names.extend(wheel.namelist())

    assert not {Path(name).name for name in names} & set(PRIVATE_FILES)
    assert not any(name.endswith("/private.py") for name in names)
    assert sum(name.endswith("/.env.example") for name in names) == 2


@pytest.mark.parametrize("kind", ["wheel", "sdist"])
@pytest.mark.distribution
def test_manifest_round_trip(
    sample_source: Path,
    sample_distributions: dict[str, Path],
    kind: str,
    project: Path,
    tmp_path: Path,
) -> None:
    adapter = get_adapter(AgentType.CODEX)
    [local] = SkillsService(sample_source).install(
        project, adapter.skills_directory, names=[SkillName.PYTHON_WRITE_API_TESTS]
    )

    destination = tmp_path / kind
    package = install_package(sample_distributions[kind], destination)
    source = Path("skills/python/python-write-api-tests")
    assert directory_files(package.resources / source) == directory_files(sample_source / source)

    args = ["skills", "install", "--skill", SkillName.PYTHON_WRITE_API_TESTS]
    _run_cli(package, destination, args)
    installed = destination / adapter.skills_directory / SkillName.PYTHON_WRITE_API_TESTS

    assert directory_files(installed) == directory_files(local.destination)
    config = sample_source / "examples/python/projects/chat/pytest.ini"
    assert (installed / "assets/pytest.ini").read_bytes() == config.read_bytes()
    assert not (installed / "skill.yaml").exists()
    assert not (installed / "examples/python/projects/chat/pytest.ini").exists()

    for page in installed.rglob("*.md"):
        assert_local_links(page, installed)

    _run_examples(installed)
    assert "unchanged" in _run_cli(package, destination, args)


def _run_examples(skill: Path) -> None:
    subprocess.run(
        [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "builders", "schemas"],
        cwd=skill / "examples/python/concepts",
        check=True,
    )


@pytest.mark.parametrize("name", list(SkillName))
@pytest.mark.distribution
def test_individual_skill_from_archive(
    installed_package: InstalledPackage, project: Path, name: SkillName
) -> None:
    args = ["skills", "install", "--skill", name.value]
    _run_cli(installed_package, project, [*args, "--dry-run"])
    assert not list(project.iterdir())

    _run_cli(installed_package, project, args)
    directory = project / ".agents/skills"
    assert list(directory.iterdir()) == [directory / name]
    [skill] = SkillsService(ROOT).list_skills(names=[name])
    assert directory_files(directory / name) == SkillBuilder(ROOT).build(skill)
    assert "unchanged" in _run_cli(installed_package, project, args)
