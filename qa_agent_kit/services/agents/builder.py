from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path

from qa_agent_kit.errors import KitError
from qa_agent_kit.models.agents import ProjectInstructions
from qa_agent_kit.services.agents.manifest import load_context, load_rules, load_sections
from qa_agent_kit.services.agents.schema import AgentsSectionSchema


@dataclass(frozen=True)
class _InstructionRule:
    source: Path
    text: str


@dataclass(frozen=True)
class _InstructionSection:
    title: str
    directory: Path
    rules: tuple[_InstructionRule, ...]


class AgentsBuilder:
    def __init__(self, root: Path) -> None:
        self._standards = root / "standards"

    def build(self, instructions: Sequence[ProjectInstructions]) -> bytes:
        contexts = [load_context(item.path) for item in instructions]
        sections = list(self._sections(instructions))

        _validate_sections(sections)
        return _render(contexts, sections)

    def _sections(
        self, instructions: Sequence[ProjectInstructions]
    ) -> Iterator[_InstructionSection]:
        for item in instructions:
            directory = item.path.parent
            for section in load_sections(directory):
                yield _InstructionSection(
                    title=section.title, directory=directory, rules=self._rules(section)
                )

    def _rules(self, section: AgentsSectionSchema) -> tuple[_InstructionRule, ...]:
        return tuple(
            _InstructionRule(source=path, text=text)
            for path in section.standards
            for text in load_rules(self._standards / path)
        )


def _validate_sections(sections: list[_InstructionSection]) -> None:
    titles: dict[str, Path] = {}
    sources: dict[str, Path] = {}
    for section in sections:
        if section.title in titles:
            raise KitError(
                f"Duplicate section '{section.title}' in {titles[section.title]} and {section.directory}"
            )
        titles[section.title] = section.directory

        for rule in section.rules:
            if rule.text in sources:
                raise KitError(
                    f"Duplicate rule in {sources[rule.text]} and {rule.source}: {rule.text}"
                )
            sources[rule.text] = rule.source


def _render(contexts: list[str], sections: list[_InstructionSection]) -> bytes:
    blocks = contexts.copy()
    for section in sections:
        blocks.append(f"## {section.title}")
        blocks.append("\n".join(f"- {rule.text}" for rule in section.rules))

    return ("\n\n".join(blocks) + "\n").encode("utf-8")
