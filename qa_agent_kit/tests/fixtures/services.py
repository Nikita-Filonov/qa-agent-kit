from pathlib import Path

import pytest

from qa_agent_kit.adapters.base import AgentAdapter
from qa_agent_kit.adapters.factory import get_adapter
from qa_agent_kit.adapters.types import AgentType
from qa_agent_kit.services.agents.service import AgentsService
from qa_agent_kit.services.mcp.service import MCPService
from qa_agent_kit.services.skills.service import SkillsService


@pytest.fixture(params=list(AgentType))
def adapter(request: pytest.FixtureRequest) -> AgentAdapter:
    return get_adapter(request.param)


@pytest.fixture
def skills_service(catalog: Path) -> SkillsService:
    return SkillsService(catalog)


@pytest.fixture
def mcp_service(catalog: Path) -> MCPService:
    return MCPService(catalog)


@pytest.fixture
def agents_service(catalog: Path) -> AgentsService:
    return AgentsService(catalog)
