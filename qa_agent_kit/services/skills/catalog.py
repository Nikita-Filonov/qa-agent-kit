from collections.abc import Sequence
from pathlib import Path

from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files.paths import validate_directory
from qa_agent_kit.models.languages import DEFAULT_LANGUAGE, Language
from qa_agent_kit.models.skills.model import Skill
from qa_agent_kit.models.skills.names import SkillName, SkillSelection

SKILLS: dict[Language, tuple[SkillName, ...]] = {
    Language.BASE: (
        SkillName.QA_ANALYZE_COVERAGE,
        SkillName.QA_ANALYZE_PROJECT,
        SkillName.QA_DEBUG_TESTS,
        SkillName.QA_DESIGN_TEST_SCENARIOS,
        SkillName.QA_REFACTOR_TESTS,
        SkillName.QA_REVIEW_TESTS,
    ),
    Language.GO: (
        SkillName.GO_CONFIGURE_TEST_CI,
        SkillName.GO_REFACTOR_AXIOM_TESTS,
        SkillName.GO_SETUP_AXIOM,
        SkillName.GO_WRITE_API_TESTS,
        SkillName.GO_WRITE_GRPC_TESTS,
        SkillName.GO_WRITE_ISOLATED_TESTS,
    ),
    Language.PYTHON: (
        SkillName.PYTHON_CONFIGURE_TEST_CI,
        SkillName.PYTHON_WRITE_API_TESTS,
        SkillName.PYTHON_WRITE_GRPC_TESTS,
        SkillName.PYTHON_WRITE_ISOLATED_TESTS,
        SkillName.PYTHON_WRITE_LOAD_TESTS,
        SkillName.PYTHON_WRITE_UI_TESTS,
        SkillName.PYTHON_WRITE_WEBSOCKET_TESTS,
    ),
}


_LANGUAGE_BY_SKILL = {name: group for group, names in SKILLS.items() for name in names}
_SKILL_ORDER = {name: index for index, name in enumerate(_LANGUAGE_BY_SKILL)}


class SkillCatalog:
    def __init__(self, directory: Path) -> None:
        self.directory = directory

    def select(
        self,
        language: Language | SkillSelection = DEFAULT_LANGUAGE,
        names: Sequence[SkillName] = (),
    ) -> list[Skill]:
        if names:
            ordered = sorted(set(names), key=_SKILL_ORDER.__getitem__)
            return [self._skill(name) for name in ordered]

        groups = tuple(Language) if language is SkillSelection.ALL else language.groups
        return [self._skill(name) for group in groups for name in SKILLS[group]]

    def _skill(self, name: SkillName) -> Skill:
        group = _LANGUAGE_BY_SKILL[name]
        directory = self.directory / group / name
        validate_directory(directory)
        entry = directory / "SKILL.md"
        if entry.is_symlink() or not entry.is_file():
            raise KitError(f"Missing or linked skill entry: {entry}")

        return Skill(name=name, language=group, directory=directory)
