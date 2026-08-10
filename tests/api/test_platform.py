from unittest.mock import patch

import pytest
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db


def test_liveness_ping_and_readiness_use_stable_envelopes(api_client: APIClient) -> None:
    up = api_client.get("/up", HTTP_ACCEPT="application/json")
    ping = api_client.get("/api/v1/ping", HTTP_ACCEPT="application/json")
    ready = api_client.get("/ready", HTTP_ACCEPT="application/json")

    assert up.status_code == ping.status_code == ready.status_code == 200
    assert up.json()["data"]["status"] == "ok"
    assert ping.json()["data"] == {"service": "rvwood-api", "status": "ok", "version": "v1"}
    assert ready.json()["data"]["dependencies"] == {"database": "ok", "cache": "ok"}
    assert ping["X-Request-Id"] == ping.json()["meta"]["request_id"]


def test_request_id_is_preserved_or_replaced(api_client: APIClient) -> None:
    preserved = api_client.get("/api/v1/ping", HTTP_X_REQUEST_ID="request-1234")
    replaced = api_client.get("/api/v1/ping", HTTP_X_REQUEST_ID="bad")

    assert preserved["X-Request-Id"] == "request-1234"
    assert replaced["X-Request-Id"] != "bad"
    assert replaced["X-Request-Id"] == replaced.json()["meta"]["request_id"]


def test_json_renderer_accepts_wildcard_accept(api_client: APIClient) -> None:
    response = api_client.get("/api/v1/ping", HTTP_ACCEPT="*/*")

    assert response.status_code == 200
    assert response["Content-Type"].startswith("application/json")


def test_non_json_request_body_returns_safe_415(api_client: APIClient) -> None:
    response = api_client.post(
        "/api/v1/admin/products",
        data="name=bad",
        content_type="application/x-www-form-urlencoded",
        HTTP_ACCEPT="application/json",
    )

    assert response.status_code == 415
    assert response.json()["error"]["code"] == "UNSUPPORTED_MEDIA_TYPE"


def test_readiness_returns_503_when_cache_fails(api_client: APIClient) -> None:
    with patch("apps.core.views.cache.set", side_effect=RuntimeError("cache details must not leak")):
        response = api_client.get("/ready", HTTP_ACCEPT="application/json")

    assert response.status_code == 503
    assert response.json()["error"]["code"] == "SERVICE_UNAVAILABLE"
    assert response.json()["error"]["details"]["dependencies"]["cache"] == "failed"
    assert "cache details" not in str(response.json())
