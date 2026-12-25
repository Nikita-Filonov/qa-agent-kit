from collections.abc import Hashable
from pathlib import Path

import yaml
from yaml.nodes import MappingNode

from qa_agent_kit.errors import KitError


class UniqueKeyLoader(yaml.SafeLoader):
    def construct_mapping(self, node: MappingNode, deep: bool = False) -> dict[Hashable, object]:
        mapping: dict[Hashable, object] = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str):
                raise ValueError("YAML mapping keys must be strings.")
            if key in mapping:
                raise ValueError(f"Duplicate YAML key: {key}")

            mapping[key] = self.construct_object(value_node, deep=deep)

        return mapping


def load_yaml(path: Path) -> object:
    return parse_yaml(path.read_text(encoding="utf-8"), path)


def parse_yaml(text: str, path: Path) -> object:
    try:
        return yaml.load(text, Loader=UniqueKeyLoader)
    except yaml.MarkedYAMLError as error:
        mark = error.problem_mark
        location = f" at line {mark.line + 1}, column {mark.column + 1}" if mark else ""
        raise KitError(f"Invalid YAML in {path}{location}") from None
    except yaml.YAMLError:
        raise KitError(f"Invalid YAML in {path}") from None
    except ValueError as error:
        raise KitError(f"Invalid YAML in {path}: {error}") from error
