from pathlib import Path

from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files.paths import validate_directory
from qa_agent_kit.models.languages import Language
from qa_agent_kit.models.skills.model import Skill
from qa_agent_kit.models.skills.names import SkillName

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


def load_skill(directory: Path, language: Language, name: SkillName) -> Skill:
    path = directory / language / name
    validate_directory(path)

    entry = path / "SKILL.md"
    if entry.is_symlink() or not entry.is_file():
        raise KitError(f"Missing or linked skill entry: {entry}")

    return Skill(name=name, language=language, directory=path)
