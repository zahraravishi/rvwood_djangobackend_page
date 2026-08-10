from typing import Any

from drf_spectacular.utils import OpenApiResponse, inline_serializer
from rest_framework import serializers


class ResponseMetaSerializer(serializers.Serializer[dict[str, str]]):
    request_id = serializers.CharField()


class ErrorBodySerializer(serializers.Serializer[dict[str, object]]):
    code = serializers.CharField()
    message = serializers.CharField()
    fields = serializers.DictField(child=serializers.ListField(child=serializers.CharField()), required=False)  # type: ignore[assignment]
    details = serializers.DictField(required=False)


class ErrorEnvelopeSerializer(serializers.Serializer[dict[str, object]]):
    error = ErrorBodySerializer()
    meta = ResponseMetaSerializer()


def success_envelope(name: str, data: serializers.BaseSerializer[Any]) -> serializers.Serializer[object]:
    return inline_serializer(
        name=name,
        fields={"data": data, "meta": ResponseMetaSerializer()},
    )


def error_response(description: str) -> OpenApiResponse:
    return OpenApiResponse(response=ErrorEnvelopeSerializer, description=description)
