from pathlib import Path

import pytest

from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files.files import WriteStatus
from qa_agent_kit.models.languages import Language
from qa_agent_kit.services.agents.service import AgentsService


def test_context_precedes_ordered_sections(
    catalog: Path, agents_service: AgentsService, project: Path
) -> None:
    standards = catalog / "standards"
    standards.mkdir()
    (standards / "setup.md").write_text(
        "---\nrules: [Prepare data., Capture its ID.]\n---\n# Setup"
    )
    (standards / "cleanup.md").write_text("---\nrules: [Release data.]\n---\n# Details")
    (standards / "fixtures.md").write_text("---\nrules: [Use yield.]\n---\n# Example")
    (catalog / "agents/base/agents.yaml").write_text(
        "sections:\n  - title: Lifecycle\n    standards: [setup.md, cleanup.md]\n"
    )
    (catalog / "agents/python/agents.yaml").write_text(
        "sections:\n  - title: Fixtures\n    standards: [fixtures.md]\n"
    )

    planned = agents_service.init(project, dry_run=True)
    assert planned.status is WriteStatus.CREATED
    assert not planned.path.exists()

    result = agents_service.init(project)
    assert result.path.read_text() == (
        "# Project rules\nOwn test data.\n\n## Python\nUse project fixtures.\n\n"
        "## Lifecycle\n\n- Prepare data.\n- Capture its ID.\n- Release data.\n\n"
        "## Fixtures\n\n- Use yield.\n"
    )
    assert agents_service.init(project).status is WriteStatus.UNCHANGED


@pytest.mark.parametrize(
    ("title", "rule", "error"),
    [
        ("Setup", "Open client.", "Duplicate section"),
        ("Fixtures", "Create user.", "Duplicate rule"),
    ],
)
def test_conflicts_across_manifests_prevent_writes(
    catalog: Path, agents_service: AgentsService, project: Path, title: str, rule: str, error: str
) -> None:
    standards = catalog / "standards"
    standards.mkdir()
    (standards / "users.md").write_text("---\nrules: [Create user.]\n---\n")
    (standards / "fixtures.md").write_text(f"---\nrules: [{rule}]\n---\n")
    (catalog / "agents/base/agents.yaml").write_text(
        "sections:\n  - title: Setup\n    standards: [users.md]\n"
    )
    (catalog / "agents/python/agents.yaml").write_text(
        f"sections:\n  - title: {title}\n    standards: [fixtures.md]\n"
    )

    with pytest.raises(KitError, match=error):
        agents_service.init(project)
    assert not (project / "AGENTS.md").exists()


def test_only_selected_languages_are_validated(
    catalog: Path, agents_service: AgentsService, project: Path
) -> None:
    (catalog / "agents/go/agents.yaml").write_text(
        "sections:\n  - title: Runners\n    standards: [go/runners.md]\n"
    )

    with pytest.raises(KitError, match="runners.md"):
        agents_service.init(project, language=Language.GO, dry_run=True)
    assert not (project / "AGENTS.md").exists()
    assert agents_service.init(project, language=Language.BASE).status is WriteStatus.CREATED
