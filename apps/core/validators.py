import json
from typing import Any

from rest_framework import serializers

MAX_JSON_KEYS = 100
MAX_JSON_DEPTH = 8
MAX_JSON_NODES = 1_000
MAX_JSON_BYTES = 50_000


def validate_bounded_json_object(value: Any) -> dict[str, Any] | None:
    if value is None:
        return None
    if not isinstance(value, dict):
        raise serializers.ValidationError("Must be a JSON object.")
    nodes = 0

    def walk(node: Any, depth: int) -> None:
        nonlocal nodes
        nodes += 1
        if nodes > MAX_JSON_NODES:
            raise serializers.ValidationError("The JSON object contains too many values.")
        if depth > MAX_JSON_DEPTH:
            raise serializers.ValidationError("The JSON object is nested too deeply.")
        if isinstance(node, dict):
            if len(node) > MAX_JSON_KEYS:
                raise serializers.ValidationError("A JSON object contains too many keys.")
            for key, child in node.items():
                if not isinstance(key, str):
                    raise serializers.ValidationError("JSON object keys must be strings.")
                walk(child, depth + 1)
        elif isinstance(node, list):
            for child in node:
                walk(child, depth + 1)
        elif node is not None and not isinstance(node, (str, int, float, bool)):
            raise serializers.ValidationError("The JSON object contains an unsupported value.")

    walk(value, 1)
    encoded = json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()
    if len(encoded) > MAX_JSON_BYTES:
        raise serializers.ValidationError("The JSON object is too large.")
    return value


class BoundedJsonObjectField(serializers.JSONField):
    def to_internal_value(self, data: Any) -> Any:
        value = super().to_internal_value(data)
        return validate_bounded_json_object(value)
