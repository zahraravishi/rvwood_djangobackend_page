import logging
from typing import Any

from rest_framework import exceptions, status
from rest_framework.response import Response
from rest_framework.views import exception_handler

from .domain import DomainConflictError
from .middleware import get_request_id
from .responses import error_payload

logger = logging.getLogger(__name__)


def flatten_validation_errors(value: Any, prefix: str = "") -> dict[str, list[str]]:
    fields: dict[str, list[str]] = {}
    if isinstance(value, dict):
        for key, child in value.items():
            path = f"{prefix}.{key}" if prefix else str(key)
            fields.update(flatten_validation_errors(child, path))
    elif isinstance(value, list):
        if value and all(not isinstance(child, (dict, list)) for child in value):
            fields[prefix or "non_field_errors"] = ["invalid"]
        else:
            for index, child in enumerate(value):
                path = f"{prefix}.{index}" if prefix else str(index)
                fields.update(flatten_validation_errors(child, path))
    else:
        fields[prefix or "non_field_errors"] = ["invalid"]
    return fields


def api_exception_handler(exc: Exception, context: dict[str, Any]) -> Response:
    request = context["request"]
    if isinstance(exc, DomainConflictError):
        return Response(
            error_payload(request, exc.code, str(exc), fields=exc.fields),
            status=status.HTTP_409_CONFLICT,
        )
    if isinstance(exc, exceptions.ValidationError):
        return Response(
            error_payload(
                request,
                "VALIDATION_FAILED",
                "The request is invalid.",
                fields=flatten_validation_errors(exc.detail),
            ),
            status=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )

    response = exception_handler(exc, context)
    if response is not None:
        code, message = {
            status.HTTP_400_BAD_REQUEST: ("HTTP_ERROR", "The request could not be completed."),
            status.HTTP_401_UNAUTHORIZED: ("UNAUTHENTICATED", "Authentication is required."),
            status.HTTP_403_FORBIDDEN: ("FORBIDDEN", "This action is not permitted."),
            status.HTTP_404_NOT_FOUND: ("NOT_FOUND", "The requested resource was not found."),
            status.HTTP_405_METHOD_NOT_ALLOWED: (
                "METHOD_NOT_ALLOWED",
                "The HTTP method is not allowed for this resource.",
            ),
            status.HTTP_406_NOT_ACCEPTABLE: ("NOT_ACCEPTABLE", "The requested response format is not available."),
            status.HTTP_415_UNSUPPORTED_MEDIA_TYPE: (
                "UNSUPPORTED_MEDIA_TYPE",
                "The request body must use application/json.",
            ),
            status.HTTP_429_TOO_MANY_REQUESTS: ("RATE_LIMITED", "Too many requests."),
        }.get(response.status_code, ("HTTP_ERROR", "The request could not be completed."))
        response.data = error_payload(request, code, message)
        return response

    logger.exception("Unhandled API exception", extra={"request_id": get_request_id(request)})
    return Response(
        error_payload(request, "INTERNAL_ERROR", "An unexpected error occurred."),
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
