import pytest
from rest_framework import serializers

from apps.core.validators import validate_bounded_json_object


def test_bounded_json_accepts_nested_primitives() -> None:
    value = {"wood": "oak", "dimensions": [10, 20], "metadata": {"local": True, "note": None}}
    assert validate_bounded_json_object(value) == value


@pytest.mark.parametrize(
    "value",
    [
        [],
        {"deep": {"a": {"b": {"c": {"d": {"e": {"f": {"g": {"h": 1}}}}}}}}},
        {str(index): index for index in range(101)},
        {"large": "x" * 50_001},
        {"nodes": list(range(1_001))},
    ],
)
def test_bounded_json_rejects_pathological_structures(value: object) -> None:
    with pytest.raises(serializers.ValidationError):
        validate_bounded_json_object(value)
