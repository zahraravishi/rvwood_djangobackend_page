from typing import Any

from rest_framework.response import Response

from .middleware import get_request_id


def api_success(request: Any, data: Any, status: int = 200, meta: dict[str, Any] | None = None) -> Response:
    return Response(
        {"data": data, "meta": {**(meta or {}), "request_id": get_request_id(request)}},
        status=status,
    )


def error_payload(
    request: Any,
    code: str,
    message: str,
    *,
    fields: dict[str, list[str]] | None = None,
    details: dict[str, Any] | None = None,
) -> dict[str, Any]:
    error: dict[str, Any] = {"code": code, "message": message}
    if fields:
        error["fields"] = fields
    if details:
        error["details"] = details
    return {"error": error, "meta": {"request_id": get_request_id(request)}}
