from dataclasses import dataclass
from pathlib import Path

from qa_agent_kit.models.languages import Language
from qa_agent_kit.models.skills.names import SkillName


@dataclass(frozen=True)
class Skill:
    name: SkillName
    language: Language
    directory: Path


@dataclass(frozen=True, kw_only=True)
class SkillSource:
    source: Path
    target: Path
