from pathlib import Path, PureWindowsPath
from typing import Annotated

from pydantic import BeforeValidator

from qa_agent_kit.errors import KitError


def validate_directory(path: Path) -> None:
    for parent in (path, *path.parents):
        if parent.is_symlink():
            raise KitError(f"Use a real directory, not a symbolic link: {parent}")
        if parent.exists() and not parent.is_dir():
            raise KitError(f"Expected a directory: {parent}")


def validate_relative_path(path: Path) -> None:
    if not path.parts or path.anchor or ".." in path.parts:
        raise KitError(f"Invalid file path: {path}")


def _relative_path(value: object) -> Path:
    if not isinstance(value, (str, Path)):
        raise ValueError("Expected a relative path")

    raw = value.as_posix() if isinstance(value, Path) else value
    path = Path(raw)
    if (
        not path.parts
        or ".." in path.parts
        or PureWindowsPath(raw).anchor
        or any(char in raw for char in '\\:*?"<>|\0')
        or any(part.endswith((" ", ".")) for part in path.parts)
    ):
        raise ValueError("Use a relative path with forward slashes and no '..'")

    return path


RelativePath = Annotated[Path, BeforeValidator(_relative_path)]
