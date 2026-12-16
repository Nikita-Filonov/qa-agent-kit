import json
import re
import tomllib
from pathlib import Path
from urllib.parse import unquote, urlsplit

import pytest
import yaml

from qa_agent_kit import config
from qa_agent_kit.adapters.base import AgentAdapter
from qa_agent_kit.adapters.factory import get_adapter
from qa_agent_kit.adapters.types import AgentType
from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files import WriteStatus
from qa_agent_kit.services.agents.service import AgentsService
from qa_agent_kit.services.mcp.catalog import MCPCatalog
from qa_agent_kit.services.mcp.service import MCPService
from qa_agent_kit.services.skills.service import SkillsService

ROOT = Path(__file__).resolve().parents[4]


def local_links(path: Path) -> list[Path]:
    text = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.DOTALL)
    links = []
    for match in re.finditer(r"!?\[[^\]]*\]\(([^\s)]+)\)", text):
        url = urlsplit(match.group(1))
        if not url.scheme and not url.netloc and url.path:
            links.append((path.parent / unquote(url.path)).resolve())
    return links


def test_skills_are_individually_installable() -> None:
    skills = SkillsService().list_skills()
    assert {s.language for s in skills} >= {"base", "python", "go"}
    for skill in skills:
        parts = (skill.directory / "SKILL.md").read_text(encoding="utf-8").split("---", 2)
        assert len(parts) == 3 and not parts[0].strip()
        metadata = yaml.safe_load(parts[1])
        assert metadata["name"] == skill.name
        assert re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", skill.name)
        assert len(skill.name) <= 64
        assert 0 < len(metadata["description"]) <= 1024
        assert parts[2].strip()
        assert (skill.directory / "LICENSE").is_file()
        for path in skill.directory.rglob("*.md"):
            for link in local_links(path):
                assert link.is_relative_to(skill.directory.resolve()), path
                assert link.exists(), (path, link)


def test_mcp_definitions_render_for_every_client() -> None:
    catalog = MCPCatalog(config.CONTENT_ROOT / "mcp")
    servers = catalog.servers()
    assert servers
    for server in servers.values():
        if server.requires_url:
            server = server.model_copy(update={"url": "https://example.com/api/mcp"})
        for agent in AgentType:
            adapter = get_adapter(agent)
            entries = {server.name: adapter.server_config(server)}
            text = adapter.merge_config(None, entries)
            assert adapter.merge_config(text, entries) == text


def test_documentation_links_and_languages() -> None:
    paths = [ROOT / "README.md", ROOT / "AGENTS.md"]
    for name in ["docs", "prompts", "agents", "mcp"]:
        paths.extend((ROOT / name).rglob("*.md"))
    for path in paths:
        for link in local_links(path):
            assert link.is_relative_to(ROOT), path
            assert link.exists(), (path, link)
    assert {item.language for item in AgentsService().list_languages()} >= {"python", "go", "base"}


def test_gitlab_connection_for_every_client(project: Path, adapter: AgentAdapter) -> None:
    service = MCPService()
    with pytest.raises(KitError, match="needs --url"):
        service.install(project, adapter, name="gitlab")
    assert list(project.iterdir()) == []

    endpoint = "https://gitlab.example.com/api/v4/mcp"
    result = service.install(project, adapter, name="gitlab", url=endpoint)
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

    repeated = service.install(project, adapter, name="gitlab", url=endpoint)
    assert repeated.status is WriteStatus.UNCHANGED
    assert result.path.read_text(encoding="utf-8") == original
