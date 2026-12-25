import json
import math
from decimal import Decimal, InvalidOperation

from qa_agent_kit.errors import KitError


def parse_config(original: str | None) -> dict[str, object]:
    if original is None:
        return {}

    try:
        document = json.loads(
            original,
            object_pairs_hook=_unique_object,
            parse_constant=_parse_number,
            parse_float=_parse_number,
        )
    except ValueError as error:
        raise KitError(f"Cannot read MCP JSON configuration: {error}") from error

    if not isinstance(document, dict):
        raise KitError("MCP configuration must be a JSON object.")

    return document


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise KitError(f"Duplicate JSON key: {key}. Existing configuration was kept.")
        result[key] = value

    return result


def _parse_number(raw: str) -> Decimal:
    if not math.isfinite(float(raw)):
        raise KitError("Cannot preserve non-finite numbers in MCP JSON configuration.")
    try:
        return Decimal(raw)
    except InvalidOperation:
        raise KitError("Invalid number in MCP JSON configuration.") from None


def serialize_config(document: dict[str, object]) -> str:
    text = json.dumps(
        document, indent=2, ensure_ascii=False, allow_nan=False, default=_serialize_number
    )
    return text + "\n"


def _serialize_number(value: Decimal) -> float:
    # Only a changed document needs a lossless round trip through the JSON encoder.
    number = float(value)
    if Decimal(str(number)) != value:
        raise KitError("Cannot preserve number precision in MCP JSON configuration.")
    return number
