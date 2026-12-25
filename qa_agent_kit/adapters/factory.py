from qa_agent_kit.adapters.base import AgentAdapter
from qa_agent_kit.adapters.claude_code.adapter import ClaudeCodeAdapter
from qa_agent_kit.adapters.codex.adapter import CodexAdapter
from qa_agent_kit.adapters.cursor.adapter import CursorAdapter
from qa_agent_kit.adapters.gigacode.adapter import GigaCodeAdapter
from qa_agent_kit.adapters.qwen_code.adapter import QwenCodeAdapter
from qa_agent_kit.models.agents import AgentType

ADAPTERS: dict[AgentType, type[AgentAdapter]] = {
    AgentType.CODEX: CodexAdapter,
    AgentType.CLAUDE_CODE: ClaudeCodeAdapter,
    AgentType.CURSOR: CursorAdapter,
    AgentType.GIGACODE: GigaCodeAdapter,
    AgentType.QWEN_CODE: QwenCodeAdapter,
}


def get_adapter(agent: AgentType) -> AgentAdapter:
    return ADAPTERS[agent]()
