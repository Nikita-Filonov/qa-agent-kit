from pathlib import Path
from typing import Any

import yaml
from yaml.nodes import MappingNode

from qa_agent_kit.errors import KitError


class UniqueKeyLoader(yaml.SafeLoader):
    def construct_mapping(self, node: MappingNode, deep: bool = False) -> dict[Any, Any]:
        mapping: dict[Any, Any] = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str):
                raise ValueError("YAML mapping keys must be strings.")
            if key in mapping:
                raise ValueError(f"Duplicate YAML key: {key}")

            mapping[key] = self.construct_object(value_node, deep=deep)

        return mapping


def load_yaml(path: Path) -> object:
    try:
        return yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)
    except (yaml.YAMLError, ValueError) as error:
        raise KitError(f"Invalid YAML in {path}: {error}") from error
