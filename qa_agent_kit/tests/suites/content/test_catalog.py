import json
import re
import tomllib
from pathlib import Path

import pytest
import yaml

from qa_agent_kit import config
from qa_agent_kit.adapters.base import AgentAdapter
from qa_agent_kit.adapters.factory import ADAPTERS, get_adapter
from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files.files import WriteStatus
from qa_agent_kit.models.agents import AgentType
from qa_agent_kit.models.languages import Language
from qa_agent_kit.models.mcp.names import MCPServerName
from qa_agent_kit.models.skills.names import SkillName
from qa_agent_kit.services.agents.manifest import load_sections
from qa_agent_kit.services.agents.service import AgentsService
from qa_agent_kit.services.mcp.catalog import MCPCatalog
from qa_agent_kit.services.mcp.schema import InstanceServer
from qa_agent_kit.services.mcp.service import MCPService
from qa_agent_kit.services.skills.catalog import SKILLS
from qa_agent_kit.services.skills.manifest import load_manifest
from qa_agent_kit.services.skills.service import SkillsService
from qa_agent_kit.tests.markdown import assert_local_links, markdown_links

ROOT = Path(__file__).resolve().parents[4]


def test_catalog_matches_repository() -> None:
    assert set(ADAPTERS) == set(AgentType)
    assert set(SKILLS) == set(Language)
    assert {p.name for p in (ROOT / "examples").iterdir() if p.is_dir()} == set(Language) - {
        Language.BASE
    }
    names = [name for group in SKILLS.values() for name in group]
    assert len(set(names)) == len(names) == len(SkillName)

    for folder in ("skills", "agents", "standards"):
        groups = {p.name for p in (ROOT / folder).iterdir() if p.is_dir()}
        assert groups == set(Language), folder

    for group, expected in SKILLS.items():
        directory = ROOT / "skills" / group
        assert {p.name for p in directory.iterdir() if p.is_dir()} == set(expected)
        instructions = ROOT / "agents" / group
        assert (instructions / "AGENTS.md").is_file()
        assert (instructions / "agents.yaml").is_file()
        for section in load_sections(instructions):
            assert all(path.parts[0] == group for path in section.standards), section.title

    assert {p.name for p in (ROOT / "mcp").glob("*.yaml")} == {
        f"{server}.yaml" for server in MCPServerName
    }
    assert {p.name for p in (ROOT / "docs/mcp").iterdir() if p.is_dir()} == set(MCPServerName)


def test_prompts_cover_registered_skills() -> None:
    folder = ROOT / "prompts"
    index = folder / "README.md"
    prompts = set(folder.glob("*.md")) - {index}
    listed = [folder / link.path for link in markdown_links(index)]
    assert sorted(listed) == sorted(prompts)

    skills: list[SkillName] = []
    for prompt in prompts:
        content = prompt.read_text(encoding="utf-8")
        names = re.findall(r"^Use `([^`]+)`\.$", content, re.MULTILINE)
        assert len(names) == 1, prompt
        assert re.search(r"\[[^\]\n]+\]", content), prompt
        skills.append(SkillName(names[0]))

    assert sorted(skills) == sorted(SkillName)


@pytest.mark.parametrize("name", list(SkillName))
def test_skills_are_individually_installable(tmp_path: Path, name: SkillName) -> None:
    service = SkillsService(ROOT)
    adapter = get_adapter(AgentType.CODEX)
    [installed] = service.install(tmp_path, adapter, names=[name])
    skill = installed.skill
    assert skill.name is name
    assert (skill.directory / "skill.yaml").is_file()

    directory = installed.destination
    assert not (directory / "skill.yaml").exists()
    parts = (directory / "SKILL.md").read_text(encoding="utf-8").split("---", 2)
    assert len(parts) == 3 and not parts[0].strip()
    assert parts[2].strip()
    assert (directory / "LICENSE").is_file()
    metadata = yaml.safe_load(parts[1])
    assert metadata["name"] == skill.name
    assert metadata["metadata"]["language"] == skill.language
    assert re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", skill.name)
    assert len(skill.name) <= 64
    assert 0 < len(metadata["description"]) <= 1024
    standards = {
        Path(link.path).relative_to("standards")
        for link in markdown_links(directory / "SKILL.md")
        if link.path.startswith("standards/")
    }
    assert standards == set(load_manifest(skill.directory).standards)
    for page in directory.rglob("*.md"):
        assert_local_links(page, directory)


@pytest.mark.parametrize("language", list(Language))
def test_project_instructions_include_only_selected_rules(
    tmp_path: Path, language: Language
) -> None:
    result = AgentsService(ROOT).init(tmp_path, language)
    text = result.path.read_text(encoding="utf-8")

    headings = re.findall(r"^## (.+)$", text, re.MULTILINE)
    assert len(headings) == len(set(headings)), headings
    assert text.count("## Working rules\n") == 1
    assert ("## Python conventions\n" in text) == (language == "python")
    assert ("## Go conventions\n" in text) == (language == "go")
    assert_local_links(result.path, tmp_path)


def test_mcp_definitions_render_for_every_client() -> None:
    catalog = MCPCatalog(config.CONTENT_ROOT / "mcp")
    servers = catalog.servers()
    assert servers
    for server in servers.values():
        if isinstance(server, InstanceServer):
            server = catalog.get_server(server.name, "https://example.com/api/mcp")
        for agent in AgentType:
            adapter = get_adapter(agent)
            text = adapter.merge_config(None, server)
            assert adapter.merge_config(text, server) == text


def test_documentation_links_and_languages() -> None:
    paths = [ROOT / "README.md", ROOT / "AGENTS.md", ROOT / "CONTRIBUTING.md"]
    for name in ["docs", "evals", "prompts", "agents", "mcp"]:
        paths.extend((ROOT / name).rglob("*.md"))

    paths.extend(
        page
        for page in (ROOT / "examples").rglob("*.md")
        if not any(
            part.startswith(".") or part == "target" for part in page.relative_to(ROOT).parts
        )
    )
    for page in paths:
        assert_local_links(page, ROOT)

    assert {item.language for item in AgentsService().list_languages()} == set(Language)


def test_gitlab_connection_for_every_client(project: Path, adapter: AgentAdapter) -> None:
    service = MCPService()
    with pytest.raises(KitError, match="needs --url"):
        service.install(project, adapter, name=MCPServerName.GITLAB)
    assert list(project.iterdir()) == []

    endpoint = "https://gitlab.example.com/api/v4/mcp"
    result = service.install(project, adapter, name=MCPServerName.GITLAB, url=endpoint)
    assert result.server == "gitlab"
    original = result.path.read_text(encoding="utf-8")
    document = tomllib.loads(original) if result.path.suffix == ".toml" else json.loads(original)
    servers = document.get("mcp_servers", document.get("mcpServers"))
    expected = {"url": endpoint}
    if adapter.mcp_path in {Path(".gigacode/settings.json"), Path(".qwen/settings.json")}:
        expected = {"httpUrl": endpoint}
    if adapter.mcp_path == Path(".mcp.json"):
        expected["type"] = "http"
    assert servers == {"gitlab": expected}

    repeated = service.install(project, adapter, name=MCPServerName.GITLAB, url=endpoint)
    assert repeated.status is WriteStatus.UNCHANGED
    assert result.path.read_text(encoding="utf-8") == original
