from pathlib import Path

import pytest

from qa_agent_kit.tests.markdown import assert_local_links


@pytest.mark.parametrize(
    "link",
    [
        "[Guide](missing.md)",
        "![Diagram](missing.png)",
        "[Guide][ref]\n\n[ref]: missing.md",
        "- Steps\n    - [Guide](missing.md)",
        "[Escape](../outside.md)",
        "[Escape](%2E%2E/outside.md)",
        "[Absolute](/outside.md)",
        "[Local](file:///outside.md)",
        "[Wrong heading](#missing)",
        "[Code heading](#only-in-code)",
        "[Past end](sample.py#L1-L3)",
        "[Reversed](sample.py#L2-L1)",
        "[Invalid](sample.py#L0)",
    ],
)
def test_invalid_local_link_fails_the_content_check(tmp_path: Path, link: str) -> None:
    (tmp_path / "outside.md").write_text("outside")
    skill = tmp_path / "skill"
    skill.mkdir()
    (skill / "sample.py").write_text("first\nsecond\n")

    page = skill / "SKILL.md"
    page.write_text(f"{link}\n\n```md\n# Only in code\n```")

    with pytest.raises(AssertionError):
        assert_local_links(page, skill)


def test_links_resolve_relative_to_the_referring_document(tmp_path: Path) -> None:
    references = tmp_path / "references"
    references.mkdir()
    (references / "README.md").write_text("# Check `orders`\n## Check orders\n")
    (tmp_path / "sample.py").write_text("first\nsecond\n")

    page = references / "guide.md"
    page.write_text(
        "[First](./#check-orders) [Second](README.md#check-orders-1)\n"
        "[Line](../sample.py#L2) [Range](../sample.py#L1-L2)\n"
        "`[Inline](missing.md)`\n\n"
        "> ```md\n> [Code](missing.md)\n> ```\n\n"
        "    [Indented code](missing.md)\n"
    )

    assert_local_links(page, tmp_path)


@pytest.mark.parametrize(
    "target",
    [
        "blob/main/standards/missing.md",
        "blob/main/standards/README.md#missing",
        "tree/main/standards/README.md",
        "blob/main/examples/go/go.mod#L99999",
        "blob/main/../outside.md",
    ],
)
def test_invalid_repository_navigation_fails_offline(tmp_path: Path, target: str) -> None:
    page = tmp_path / "SKILL.md"
    page.write_text(f"[More](https://github.com/Nikita-Filonov/qa-agent-kit/{target})")
    with pytest.raises(AssertionError):
        assert_local_links(page, tmp_path)
