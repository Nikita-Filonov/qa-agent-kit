from enum import StrEnum


class AgentType(StrEnum):
    CODEX = "codex"
    CLAUDE_CODE = "claude-code"
    CURSOR = "cursor"
    GIGACODE = "gigacode"
    QWEN_CODE = "qwen-code"
