import re
from pathlib import Path

import pytest

from qa_agent_kit.adapters.factory import ADAPTERS
from qa_agent_kit.models.agents import AgentType
from qa_agent_kit.models.languages import Language
from qa_agent_kit.models.mcp.names import MCPServerName
from qa_agent_kit.models.skills.names import SkillName
from qa_agent_kit.services.agents.manifest import load_sections
from qa_agent_kit.services.agents.service import AgentsService
from qa_agent_kit.services.skills.catalog import SKILLS
from qa_agent_kit.tests.markdown import REPOSITORY, assert_local_links, markdown_links


def test_registered_clients_have_adapters() -> None:
    assert set(ADAPTERS) == set(AgentType)


def test_language_directories_match_registered_languages() -> None:
    assert {p.name for p in (REPOSITORY / "examples").iterdir() if p.is_dir()} == set(Language) - {
        Language.BASE
    }

    for folder in ("skills", "agents", "standards"):
        groups = {p.name for p in (REPOSITORY / folder).iterdir() if p.is_dir()}
        assert groups == set(Language), folder


def test_skill_catalog_matches_repository() -> None:
    assert set(SKILLS) == set(Language)
    registered = [name for names in SKILLS.values() for name in names]
    assert sorted(registered) == sorted(SkillName)

    for group, expected in SKILLS.items():
        directory = REPOSITORY / "skills" / group
        assert {p.name for p in directory.iterdir() if p.is_dir()} == set(expected), group


def test_instruction_languages_match_catalog() -> None:
    instructions = AgentsService(REPOSITORY).list_languages()
    assert [item.language for item in instructions] == list(Language)


@pytest.mark.parametrize("language", list(Language))
def test_instruction_sources_belong_to_language(language: Language) -> None:
    directory = REPOSITORY / "agents" / language
    assert (directory / "AGENTS.md").is_file()
    assert (directory / "agents.yaml").is_file()

    for section in load_sections(directory):
        assert all(path.parts[0] == language for path in section.standards), section.title


def test_mcp_files_match_registered_servers() -> None:
    assert {p.name for p in (REPOSITORY / "mcp").glob("*.yaml")} == {
        f"{server}.yaml" for server in MCPServerName
    }
    assert {p.name for p in (REPOSITORY / "docs/mcp").iterdir() if p.is_dir()} == set(MCPServerName)


def test_prompts_cover_registered_skills() -> None:
    folder = REPOSITORY / "prompts"
    index = folder / "README.md"
    prompts = set(folder.glob("*.md")) - {index}
    listed = [folder / link.path for link in markdown_links(index)]
    assert sorted(listed) == sorted(prompts)

    skills: list[SkillName] = []
    for prompt in prompts:
        content = prompt.read_text(encoding="utf-8")
        names = re.findall(r"^Use `([^`]+)`\.$", content, re.MULTILINE)
        assert len(names) == 1, prompt
        assert re.search(r"\[[^\]\n]+\]", content), prompt
        skills.append(SkillName(names[0]))

    assert sorted(skills) == sorted(SkillName)


@pytest.mark.parametrize("language", list(Language))
def test_project_instructions_include_only_selected_rules(
    tmp_path: Path, language: Language
) -> None:
    result = AgentsService(REPOSITORY).init(tmp_path, language)
    text = result.path.read_text(encoding="utf-8")

    headings = re.findall(r"^## (.+)$", text, re.MULTILINE)
    assert len(headings) == len(set(headings)), headings
    assert text.count("## Working rules\n") == 1
    assert ("## Python conventions\n" in text) == (language is Language.PYTHON)
    assert ("## Go conventions\n" in text) == (language is Language.GO)
    assert_local_links(result.path, tmp_path)


def test_documentation_links() -> None:
    paths = [REPOSITORY / "README.md", REPOSITORY / "AGENTS.md", REPOSITORY / "CONTRIBUTING.md"]
    for name in ["docs", "evals", "prompts", "agents", "mcp"]:
        paths.extend((REPOSITORY / name).rglob("*.md"))

    paths.extend(
        page
        for page in (REPOSITORY / "examples").rglob("*.md")
        if not any(
            part.startswith(".") or part == "target" for part in page.relative_to(REPOSITORY).parts
        )
    )
    for page in paths:
        assert_local_links(page, REPOSITORY)
