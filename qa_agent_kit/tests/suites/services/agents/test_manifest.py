import os
from pathlib import Path

import pytest

from qa_agent_kit.errors import KitError
from qa_agent_kit.services.agents.manifest import load_rules, load_sections


@pytest.mark.parametrize(
    "document",
    [
        "sections: []",
        "sections: []\nsections: []",
        "sections: [{title: ' ', standards: [data.md]}]",
        "sections: [{title: Data, standards: []}]",
        "sections: [{title: Data, standards: [data.md], other: value}]",
        "sections: [{title: Data, standards: [../data.md]}]",
        "sections: [{title: Data, standards: [/data.md]}]",
        r"sections: [{title: Data, standards: ['C:\data.md']}]",
    ],
)
def test_invalid_manifest_identifies_its_source(tmp_path: Path, document: str) -> None:
    (tmp_path / "agents.yaml").write_text(document)
    with pytest.raises(KitError, match="agents.yaml"):
        load_sections(tmp_path)


@pytest.mark.parametrize(
    "document",
    [
        "# Rules\n---\nrules: [Misplaced.]\n---",
        "---\nrules: [Unclosed.]",
        "---\nrules: []\n---",
        "---\nrules: ['  ']\n---",
        "---\nrules: [42]\n---",
        "---\nrules: [One.]\nrules: [Two.]\n---",
        "---\nrules: [\n---",
        "---\nrules:\n  - |\n    Line one\n    Line two\n---",
    ],
)
def test_invalid_rules_identify_the_standard(tmp_path: Path, document: str) -> None:
    path = tmp_path / "fixtures.md"
    path.write_text(document)
    with pytest.raises(KitError, match="fixtures.md"):
        load_rules(path)


def test_only_the_leading_yaml_document_supplies_rules(tmp_path: Path) -> None:
    path = tmp_path / "data.md"
    path.write_bytes(
        b'---\r\nrules: ["Read --- carefully."]\r\n---\r\n# Data\r\n---\r\nrules: [More.]'
    )
    assert load_rules(path) == ["Read --- carefully."]


@pytest.mark.skipif(os.name == "nt", reason="Creating symlinks requires Windows privileges")
def test_linked_sources_are_rejected(tmp_path: Path) -> None:
    (tmp_path / "agents.yaml").symlink_to(tmp_path / "missing")
    with pytest.raises(KitError, match="symbolic link"):
        load_sections(tmp_path)

    (tmp_path / "alias").symlink_to(tmp_path, target_is_directory=True)
    with pytest.raises(KitError, match="symbolic link"):
        load_rules(tmp_path / "alias" / "rules.md")
