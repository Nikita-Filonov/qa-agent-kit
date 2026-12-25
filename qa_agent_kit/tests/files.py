from pathlib import Path

from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.files.paths import validate_directory


def directory_files(directory: Path) -> dict[Path, bytes]:
    validate_directory(directory)
    result = {}

    for path in sorted(directory.rglob("*")):
        if path.is_symlink():
            raise KitError(f"Unexpected symbolic link: {path}")

        if path.is_file():
            result[path.relative_to(directory)] = path.read_bytes()

    return result
