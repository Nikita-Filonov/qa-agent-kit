from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from qa_agent_kit.models.languages import Language


class AgentType(StrEnum):
    CODEX = "codex"
    CLAUDE_CODE = "claude-code"
    CURSOR = "cursor"
    GIGACODE = "gigacode"
    QWEN_CODE = "qwen-code"


@dataclass(frozen=True)
class ProjectInstructions:
    language: Language
    path: Path


@dataclass(frozen=True)
class InstructionRule:
    source: Path
    text: str


@dataclass(frozen=True)
class InstructionSection:
    title: str
    directory: Path
    rules: tuple[InstructionRule, ...]
