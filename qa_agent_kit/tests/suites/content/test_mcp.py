import json
import tomllib
from pathlib import Path

import pytest

from qa_agent_kit.adapters.base import AgentAdapter
from qa_agent_kit.adapters.factory import get_adapter
from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files.files import WriteStatus
from qa_agent_kit.models.agents import AgentType
from qa_agent_kit.models.mcp.names import MCPServerName
from qa_agent_kit.services.mcp.catalog import resolve_connection
from qa_agent_kit.services.mcp.schema import InstanceServer
from qa_agent_kit.services.mcp.service import MCPService
from qa_agent_kit.tests.markdown import REPOSITORY

ENDPOINT = "https://gitlab.example.com/api/v4/mcp"


def test_mcp_definitions_render_for_every_client(adapter: AgentAdapter) -> None:
    servers = MCPService(REPOSITORY).list_servers()
    assert [server.name for server in servers] == list(MCPServerName)

    for server in servers:
        url = "https://example.com/api/mcp" if isinstance(server, InstanceServer) else None
        connection = resolve_connection(server, url)
        text = adapter.merge_config(None, connection)
        assert adapter.merge_config(text, connection) == text, server.name


def test_gitlab_requires_an_endpoint(project: Path, adapter: AgentAdapter) -> None:
    service = MCPService(REPOSITORY)

    with pytest.raises(KitError, match="requires an instance URL"):
        service.install(project, adapter, name=MCPServerName.GITLAB)

    assert not list(project.iterdir())


@pytest.mark.parametrize(
    ("agent", "expected"),
    [
        (AgentType.CODEX, {"url": ENDPOINT}),
        (AgentType.CLAUDE_CODE, {"url": ENDPOINT, "type": "http"}),
        (AgentType.CURSOR, {"url": ENDPOINT}),
        (AgentType.GIGACODE, {"httpUrl": ENDPOINT}),
        (AgentType.QWEN_CODE, {"httpUrl": ENDPOINT}),
    ],
)
def test_gitlab_connection_for_every_client(
    project: Path, agent: AgentType, expected: dict[str, str]
) -> None:
    service = MCPService(REPOSITORY)
    adapter = get_adapter(agent)

    result = service.install(project, adapter, name=MCPServerName.GITLAB, url=ENDPOINT)
    original = result.path.read_bytes()
    assert result.server is MCPServerName.GITLAB
    assert result.status is WriteStatus.CREATED
    if agent is AgentType.CODEX:
        assert tomllib.loads(original.decode())["mcp_servers"] == {"gitlab": expected}
    else:
        assert json.loads(original)["mcpServers"] == {"gitlab": expected}

    repeated = service.install(project, adapter, name=MCPServerName.GITLAB, url=ENDPOINT)
    assert repeated.status is WriteStatus.UNCHANGED
    assert result.path.read_bytes() == original
