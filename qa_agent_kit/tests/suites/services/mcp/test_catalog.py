from pathlib import Path

import pytest

from qa_agent_kit.adapters.codex import CodexAdapter
from qa_agent_kit.errors import KitError
from qa_agent_kit.services.mcp.service import MCPService


@pytest.mark.parametrize(
    "definition",
    [
        "name: [broken",
        "name: docs\nname: duplicate\n",
        "name: docs\ndescription: Docs\nurl: https://example.com\nheader_env:\n  Token: FIRST\n  Token: SECOND\n",
        "!!python/object/apply:builtins.str [hello]",
        "[]",
        "",
        "name: docs\ndescription: Docs\nurl: https://example.com\nunknown: true\n",
    ],
)
def test_invalid_yaml_definition_preserves_config(
    mcp_service: MCPService, catalog: Path, project: Path, definition: str
) -> None:
    (catalog / "mcp/servers/docs.yaml").write_text(definition)
    config = project / ".codex/config.toml"
    config.parent.mkdir()
    config.write_text('# Keep my settings\nmodel = "existing"\n')
    original = config.read_bytes()

    with pytest.raises(KitError, match=r"docs\.yaml"):
        mcp_service.install(project, CodexAdapter(), name="docs")
    assert config.read_bytes() == original


def test_duplicate_server_name_is_reported(mcp_service: MCPService, catalog: Path) -> None:
    source = catalog / "mcp/servers/browser.yaml"
    (source.parent / "duplicate.yaml").write_bytes(source.read_bytes())
    with pytest.raises(KitError, match="Duplicate MCP servers name"):
        mcp_service.catalog.servers()


def test_preset_order_and_deduplication(mcp_service: MCPService, catalog: Path) -> None:
    (catalog / "mcp/presets/starter.yaml").write_text(
        "name: starter\ndescription: Browser and docs\nservers: [docs, browser, docs]\n"
    )
    selected = mcp_service.catalog.select(name=None, preset="starter", url=None)
    assert [server.name for server in selected] == ["docs", "browser"]


@pytest.mark.parametrize("names", ["[browser, missing]", "[browser, instance]"])
def test_invalid_preset_writes_nothing(
    mcp_service: MCPService, catalog: Path, project: Path, names: str
) -> None:
    (catalog / "mcp/presets/starter.yaml").write_text(
        f"name: starter\ndescription: Invalid preset\nservers: {names}\n"
    )
    with pytest.raises(KitError):
        mcp_service.install(project, CodexAdapter(), preset="starter")
    assert list(project.iterdir()) == []


@pytest.mark.parametrize(
    "name,preset,url",
    [
        (None, "starter", "https://example.com"),
        ("docs", None, "https://example.com"),
        ("instance", None, "not-a-url"),
        ("instance", None, "https://user:password@example.com/mcp"),
    ],
)
def test_invalid_endpoint_selection_writes_nothing(
    mcp_service: MCPService, project: Path, name: str | None, preset: str | None, url: str
) -> None:
    with pytest.raises(KitError):
        mcp_service.install(project, CodexAdapter(), name=name, preset=preset, url=url)
    assert list(project.iterdir()) == []
