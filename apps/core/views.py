import logging
from typing import Any

from django.conf import settings
from django.core.cache import cache
from django.db import connection
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers, status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .responses import api_success
from .schema import error_response, success_envelope

logger = logging.getLogger(__name__)

HealthDataSerializer = inline_serializer(
    name="HealthData",
    fields={
        "service": serializers.CharField(),
        "status": serializers.CharField(),
        "version": serializers.CharField(required=False),
        "dependencies": serializers.DictField(child=serializers.CharField(), required=False),
    },
)


@extend_schema(responses={200: success_envelope("LivenessSuccess", HealthDataSerializer)})
@api_view(["GET"])
def up(request: Any) -> Response:
    return api_success(request, {"service": settings.API_SERVICE_NAME, "status": "ok", "version": settings.API_VERSION})


@extend_schema(responses={200: success_envelope("PingSuccess", HealthDataSerializer)})
@api_view(["GET"])
def ping(request: Any) -> Response:
    return api_success(request, {"service": settings.API_SERVICE_NAME, "status": "ok", "version": settings.API_VERSION})


@extend_schema(
    responses={
        200: success_envelope("ReadinessSuccess", HealthDataSerializer),
        503: error_response("A required dependency is unavailable."),
    }
)
@api_view(["GET"])
def ready(request: Any) -> Response:
    checks = {"database": "failed", "cache": "failed"}
    try:
        with connection.cursor() as cursor:
            cursor.execute("select 1")
            cursor.fetchone()
        checks["database"] = "ok"
    except Exception:
        logger.warning("Readiness database check failed")

    try:
        key = f"health:{getattr(request, 'request_id', 'unavailable')}"
        cache.set(key, "ok", 5)
        checks["cache"] = "ok" if cache.get(key) == "ok" else "failed"
        cache.delete(key)
    except Exception:
        logger.warning("Readiness cache check failed")

    if "failed" in checks.values():
        from .responses import error_payload

        return Response(
            error_payload(
                request,
                "SERVICE_UNAVAILABLE",
                "One or more required dependencies are unavailable.",
                details={"dependencies": checks},
            ),
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    return api_success(
        request,
        {"service": settings.API_SERVICE_NAME, "status": "ready", "dependencies": checks},
    )
