from qa_agent_kit.adapters.base import AgentAdapter
from qa_agent_kit.adapters.claude_code import ClaudeCodeAdapter
from qa_agent_kit.adapters.codex import CodexAdapter
from qa_agent_kit.adapters.cursor import CursorAdapter
from qa_agent_kit.adapters.types import AgentType

ADAPTERS: dict[AgentType, type[AgentAdapter]] = {
    AgentType.CODEX: CodexAdapter,
    AgentType.CLAUDE_CODE: ClaudeCodeAdapter,
    AgentType.CURSOR: CursorAdapter,
}


def get_adapter(agent: AgentType) -> AgentAdapter:
    return ADAPTERS[agent]()
