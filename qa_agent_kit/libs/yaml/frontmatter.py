from pathlib import Path

from qa_agent_kit.errors import KitError
from qa_agent_kit.libs.yaml.loader import parse_yaml


def load_frontmatter(path: Path) -> object:
    with path.open(encoding="utf-8-sig") as document:
        if next(document, "").rstrip() != "---":
            raise KitError(f"Missing YAML frontmatter in {path}")

        header: list[str] = []
        for line in document:
            if line.rstrip() == "---":
                return parse_yaml("".join(header), path)
            header.append(line)

    raise KitError(f"Unclosed YAML frontmatter in {path}")
