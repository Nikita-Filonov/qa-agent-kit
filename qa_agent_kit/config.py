from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent
CONTENT_ROOT = PACKAGE_ROOT / "resources"
if not CONTENT_ROOT.is_dir():
    CONTENT_ROOT = PACKAGE_ROOT.parent
