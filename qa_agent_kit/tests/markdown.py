import re
from collections.abc import Iterator
from pathlib import Path, PureWindowsPath
from urllib.parse import SplitResult, unquote, urlsplit

from markdown_it import MarkdownIt


class _LinkParser(MarkdownIt):
    def validateLink(self, url: str) -> bool:
        # Keep file:// and other rejected URLs visible to the assertions below.
        return True


REPOSITORY = Path(__file__).resolve().parents[2]
PROJECT_PATH = "/Nikita-Filonov/qa-agent-kit/"


_PARSER = _LinkParser("commonmark", {"inline_definitions": True}).enable("table")
_LINES = re.compile(r"L(\d+)(?:-L(\d+))?")


def markdown_links(page: Path) -> Iterator[SplitResult]:
    for token in _PARSER.parse(page.read_text(encoding="utf-8")):
        if token.type == "definition":
            yield urlsplit(token.meta["url"])

        for child in token.children or []:
            url = child.attrs.get("href") or child.attrs.get("src")
            if isinstance(url, str):
                yield urlsplit(url)


def repository_target(link: SplitResult) -> Path | None:
    if link.netloc != "github.com" or not link.path.startswith(PROJECT_PATH):
        return None

    resource = unquote(link.path.removeprefix(PROJECT_PATH))
    if not resource.startswith(("blob/", "tree/")):
        return None

    kind, branch, path = resource.split("/", 2)
    assert link.scheme == "https" and branch == "main", link.geturl()
    target = (REPOSITORY / path).resolve()
    assert target.is_relative_to(REPOSITORY), link.geturl()
    assert target.is_file() if kind == "blob" else target.is_dir(), link.geturl()
    return target


def assert_local_links(page: Path, root: Path) -> None:
    for link in markdown_links(page):
        resource = repository_target(link)
        if resource is not None:
            if link.fragment:
                page_path = resource / "README.md" if resource.is_dir() else resource
                assert_anchor(page_path, unquote(link.fragment))
            continue

        if link.scheme in {"http", "https", "mailto"}:
            continue

        path = unquote(link.path)
        assert not link.scheme and not link.netloc, (page, link.geturl())
        assert not PureWindowsPath(path).anchor and "\\" not in path, (page, path)

        target = (page.parent / path).resolve() if path else page
        assert target.is_relative_to(root), (page, target)
        assert target.exists(), (page, target)

        if link.fragment:
            document = target / "README.md" if target.is_dir() else target
            assert_anchor(document, unquote(link.fragment))


def assert_anchor(document: Path, fragment: str) -> None:
    assert document.is_file(), document
    text = document.read_text(encoding="utf-8")

    if lines := _LINES.fullmatch(fragment):
        start = int(lines[1])
        end = int(lines[2] or start)
        assert 1 <= start <= end <= len(text.splitlines()), (document, fragment)
        return

    assert fragment in _heading_anchors(text), (document, fragment)


def _heading_anchors(text: str) -> Iterator[str]:
    tokens = _PARSER.parse(text)
    seen: set[str] = set()

    for index, token in enumerate(tokens):
        if token.type != "heading_open":
            continue

        title = "".join(child.content for child in tokens[index + 1].children or [])
        slug = re.sub(r"[^\w -]", "", title.strip().lower()).replace(" ", "-")
        anchor = slug
        suffix = 0
        while anchor in seen:
            suffix += 1
            anchor = f"{slug}-{suffix}"

        seen.add(anchor)
        yield anchor
