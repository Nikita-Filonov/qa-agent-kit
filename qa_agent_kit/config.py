from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent
RESOURCE_ROOT = PACKAGE_ROOT / "resources"
SOURCE_ROOT = PACKAGE_ROOT.parent

# A broken wheel must never search sibling packages for content.
CONTENT_ROOT = (
    SOURCE_ROOT
    if not RESOURCE_ROOT.exists() and (SOURCE_ROOT / "pyproject.toml").is_file()
    else RESOURCE_ROOT
)
