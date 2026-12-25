import os
from collections.abc import Iterable
from contextlib import ExitStack, suppress
from pathlib import Path

from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files.files import staged_file
from qa_agent_kit.libs.files.paths import validate_directory


def project_directory(path: Path) -> Path:
    try:
        project = path.expanduser().absolute()
    except RuntimeError as error:
        raise KitError(f"Cannot resolve project directory: {path}") from error

    validate_directory(project)
    if not project.is_dir():
        raise KitError(f"Project directory does not exist: {project}")

    return project


def write_directory(directory: Path, files: dict[Path, bytes], *, rollback: ExitStack) -> None:
    _validate_file_paths(files)
    validate_directory(directory)

    directory.mkdir(parents=True)
    rollback.callback(_remove_empty, directory)

    for relative, content in files.items():
        path = directory / relative
        _create_parents(directory, relative, rollback)

        with staged_file(path, content) as temporary:
            identity = temporary.stat()
            os.link(temporary, path)
            rollback.callback(_remove_unchanged, path, identity, content)


def _validate_file_paths(paths: Iterable[Path]) -> None:
    for path in paths:
        if not path.parts or path.anchor or ".." in path.parts:
            raise KitError(f"Invalid file path: {path}")


def _create_parents(directory: Path, relative: Path, rollback: ExitStack) -> None:
    validate_directory(directory / relative.parent)
    for parent in reversed(relative.parents):
        folder = directory / parent
        if not folder.exists():
            folder.mkdir()
            rollback.callback(_remove_empty, folder)


def _remove_unchanged(path: Path, identity: os.stat_result, content: bytes) -> None:
    with suppress(OSError, KitError):
        validate_directory(path.parent)
        if os.path.samestat(identity, path.lstat()) and path.read_bytes() == content:
            path.unlink()


def _remove_empty(directory: Path) -> None:
    with suppress(OSError, KitError):
        validate_directory(directory)
        directory.rmdir()
