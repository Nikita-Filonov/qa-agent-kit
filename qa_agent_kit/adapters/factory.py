from qa_agent_kit.adapters.base import AgentAdapter
from qa_agent_kit.adapters.claude_code import ClaudeCodeAdapter
from qa_agent_kit.adapters.codex import CodexAdapter
from qa_agent_kit.adapters.cursor import CursorAdapter
from qa_agent_kit.adapters.gigacode import GigaCodeAdapter
from qa_agent_kit.adapters.qwen_code import QwenCodeAdapter
from qa_agent_kit.adapters.types import AgentType

ADAPTERS: dict[AgentType, type[AgentAdapter]] = {
    AgentType.CODEX: CodexAdapter,
    AgentType.CLAUDE_CODE: ClaudeCodeAdapter,
    AgentType.CURSOR: CursorAdapter,
    AgentType.GIGACODE: GigaCodeAdapter,
    AgentType.QWEN_CODE: QwenCodeAdapter,
}


def get_adapter(agent: AgentType) -> AgentAdapter:
    return ADAPTERS[agent]()
