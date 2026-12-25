import ast
import re
import tokenize
from io import StringIO
from pathlib import Path
from textwrap import dedent
from urllib.parse import SplitResult, unquote, urlsplit

import pytest

from qa_agent_kit.models.languages import Language
from qa_agent_kit.tests.markdown import assert_anchor, markdown_links, repository_target

ROOT = Path(__file__).resolve().parents[4]
STANDARDS = ROOT / "standards"
EXAMPLES = ROOT / "examples"
SECTIONS = tuple(Language)
PAGES = sorted(STANDARDS.rglob("*.md"))
FENCE = re.compile(r"^```(\w+)\n(.*?)^```$", re.MULTILINE | re.DOTALL)
LINES = re.compile(r"L(\d+)-L(\d+)")
PUBLIC_HOSTS = {
    "allurereport.org",
    "docs.confluent.io",
    "docs.locust.io",
    "docs.pydantic.dev",
    "docs.pytest.org",
    "github.com",
    "go.dev",
    "grpc.io",
    "pkg.go.dev",
    "playwright.dev",
    "protobuf.dev",
    "pytest-asyncio.readthedocs.io",
    "pytest-xdist.readthedocs.io",
    "websockets.readthedocs.io",
    "www.python-httpx.org",
}


def _resolve(page: Path, link: SplitResult) -> Path:
    if link.scheme:
        target = repository_target(link)
        assert target, (page, link)
        return target
    return (page.parent / unquote(link.path)).resolve() if link.path else page


def _repository_targets(page: Path) -> set[Path]:
    return {
        _resolve(page, link)
        for link in markdown_links(page)
        if repository_target(link) or not (link.scheme or link.netloc)
    }


def test_standards_are_listed_in_their_section_index() -> None:
    root = STANDARDS / "README.md"
    indexes = {STANDARDS / name / "README.md" for name in SECTIONS}
    assert indexes <= _repository_targets(root)

    listed = {root, *indexes}
    for index in indexes:
        targets = _repository_targets(index)
        articles = set(index.parent.rglob("*.md")) - {index}
        assert articles, index
        assert articles <= targets, (index, articles - targets)
        listed.update(articles)
    assert listed == set(PAGES)


@pytest.mark.parametrize("language", [Language.PYTHON, Language.GO])
def test_each_concept_has_a_matching_standard(language: Language) -> None:
    concepts = EXAMPLES / language / "concepts"
    topics = [
        path
        for path in concepts.rglob("*/README.md")
        if not any(part.startswith(".") for part in path.relative_to(concepts).parts)
    ]
    assert topics, concepts

    for readme in topics:
        topic = readme.parent.relative_to(concepts).as_posix().replace("_", "-")
        section = "ui" if topic in {"components", "elements", "pages"} else "concepts"
        article = STANDARDS / language / section / f"{topic}.md"
        assert article.is_file(), article
        assert readme in _repository_targets(article), (article, readme)


def test_standards_link_to_existing_files_and_anchors() -> None:
    for page in PAGES:
        for link in markdown_links(page):
            if link.scheme or link.netloc:
                assert link.scheme == "https" and link.netloc in PUBLIC_HOSTS, (page, link.geturl())
                if not repository_target(link):
                    continue
            elif page.name != "README.md":
                assert not link.path, (page, "Use a public link for optional navigation", link)

            path = _resolve(page, link)
            assert path.is_relative_to(STANDARDS) or path.is_relative_to(EXAMPLES), (
                page,
                link.geturl(),
            )
            assert path.is_file(), (page, link.geturl())
            if link.fragment:
                assert_anchor(path, unquote(link.fragment))


def test_markdown_tables_are_aligned() -> None:
    tables = re.compile(r"^(?:\|[^\n]*(?:\n|$))+", re.MULTILINE)
    pipe = re.compile(r"(?<!\\)\|")  # A literal pipe in a type union is escaped in Markdown.
    pages = [ROOT / "README.md", ROOT / "AGENTS.md", ROOT / "CONTRIBUTING.md", *PAGES]
    for folder in ("agents", "examples", "docs", "evals", "mcp", "skills", "prompts"):
        pages.extend(
            page
            for page in (ROOT / folder).rglob("*.md")
            if not any(
                part.startswith(".") or part == "target" for part in page.relative_to(ROOT).parts
            )
        )
    for page in pages:
        prose = FENCE.sub("", page.read_text(encoding="utf-8"))
        for table in tables.finditer(prose):
            rows = table[0].splitlines()
            assert len(rows) >= 2 and re.fullmatch(r"\|(?: -{3,} \|)+", rows[1]), (page, rows[0])
            columns = [match.start() for match in pipe.finditer(rows[1])]
            for row in rows:
                assert row.endswith("|"), (page, row)
                assert [match.start() for match in pipe.finditer(row)] == columns, (page, row)


def _validate_python_start(source: str, start: int, path: Path) -> None:
    # Track stacked and multiline decorators even on Python versions older than the examples.
    decorator = None
    for token in tokenize.generate_tokens(StringIO(source).readline):
        if token.start[0] >= start:
            break
        if token.string == "@" and token.line.lstrip().startswith("@"):
            decorator = decorator or token.start[0]
        elif token.string in {"def", "class"}:
            decorator = None
    assert decorator is None, f"{path}:{start} omits a decorator at line {decorator}"


def test_excerpts_match_the_linked_example_lines() -> None:
    for page in PAGES:
        text = page.read_text(encoding="utf-8")
        blocks = list(FENCE.finditer(text))
        assert text.count("```") == len(blocks) * 2, page
        for block in blocks:
            previous = text[: block.start()].rstrip().splitlines()[-1]
            source = re.fullmatch(r"\[[^\]\n]+\]\(([^)\s]+)\)", previous)
            assert source, (page, previous)
            link = urlsplit(source[1])
            path = _resolve(page, link)
            assert path.is_relative_to(EXAMPLES), (page, path)
            assert block[1] == {".py": "python", ".go": "go"}.get(path.suffix), (page, path)

            lines = LINES.fullmatch(link.fragment)
            assert lines, (page, link.fragment)
            start, end = map(int, lines.groups())
            content = path.read_text(encoding="utf-8")
            assert block[2].splitlines() == content.splitlines()[start - 1 : end], (page, source[1])
            if path.suffix == ".py":
                _validate_python_start(content, start, path)
                ast.parse(dedent(block[2]), filename=str(page))


def test_standards_use_public_references_and_synthetic_endpoints() -> None:
    private_path = re.compile(r"file://|/(?:Users|home)/|[A-Z]:\\Users\\")
    for page in PAGES:
        text = page.read_text(encoding="utf-8")
        assert not private_path.search(text), page
        for url in re.findall(r"https?://[^\s)\"']+", text):
            host = urlsplit(url).hostname
            assert host in PUBLIC_HOSTS or host in {"127.0.0.1", "checkout.example"}, (page, url)
