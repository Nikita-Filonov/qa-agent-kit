from collections.abc import Iterator
from pathlib import Path

from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files.paths import validate_directory

_EXCLUDED = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".mypy_cache",
    ".idea",
    ".vscode",
    ".ds_store",
    ".ssh",
    ".aws",
    ".pypirc",
    ".netrc",
    ".npmrc",
    "node_modules",
    "target",
    "build",
    "dist",
    "allure-results",
    "allure-report",
    "test-results",
    "playwright-report",
    "htmlcov",
    "coverage.xml",
    "artifacts",
    "reports",
    ".secrets",
    "secrets",
    "credentials.json",
    "secrets.yaml",
    "secrets.yml",
    "secrets.json",
    "id_rsa",
    "id_ed25519",
}


def _is_excluded_name(name: str) -> bool:
    name = name.casefold()
    return (
        name in _EXCLUDED
        or (name.startswith(".env") and name != ".env.example")
        or name.startswith(".coverage")
        or name.endswith((".pyc", ".pyo", ".log", ".key", ".pem", ".p12", ".pfx"))
    )


def is_excluded(path: Path) -> bool:
    return any(_is_excluded_name(name) for name in path.parts)


def source_files(root: Path, source: Path) -> Iterator[Path]:
    if not source.parts or source.anchor or ".." in source.parts or is_excluded(source):
        raise KitError(f"Invalid skill source: {source}")

    path = root / source
    validate_directory(path.parent)
    if not path.exists() and not path.is_symlink():
        raise KitError(f"Source file does not exist: {source}")

    yield from _walk_files(path)


def read_skill_files(directory: Path) -> dict[Path, bytes]:
    validate_directory(directory)
    return {path.relative_to(directory): path.read_bytes() for path in _walk_files(directory)}


def _walk_files(path: Path) -> Iterator[Path]:
    if path.is_symlink():
        raise KitError(f"Skills cannot contain symbolic links: {path}")

    if path.is_file():
        yield path
        return

    if not path.is_dir():
        raise KitError(f"Expected a regular file or directory: {path}")

    for child in sorted(path.iterdir()):
        if not _is_excluded_name(child.name):
            yield from _walk_files(child)
