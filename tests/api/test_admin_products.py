from typing import Any
from unittest.mock import patch

import pytest
from django.db import IntegrityError, connection
from django.test.utils import CaptureQueriesContext
from rest_framework.test import APIClient

from apps.catalog.models import Product, ProductImage, ProductVariant
from apps.catalog.services.product_writer import ProductWriter
from apps.inventory.models import Inventory
from tests.factories import clone_payload, create_aggregate, create_category

pytestmark = pytest.mark.django_db


def post(client: APIClient, payload: dict[str, Any]) -> Any:
    return client.post("/api/v1/admin/products", payload, format="json", HTTP_ACCEPT="application/json")


def patch_product(client: APIClient, product: Product, payload: dict[str, Any]) -> Any:
    return client.patch(
        f"/api/v1/admin/products/{product.pk}",
        payload,
        format="json",
        HTTP_ACCEPT="application/json",
    )


def test_create_and_show_complete_product_aggregate(api_client: APIClient) -> None:
    categories = [create_category("cabinetry"), create_category("furniture")]
    payload = clone_payload()
    payload["category_ids"] = [category.pk for category in categories]

    created = post(api_client, payload)

    assert created.status_code == 201, created.json()
    data = created.json()["data"]
    assert data["name"] == "Oak cabinet"
    assert [item["id"] for item in data["categories"]] == [category.pk for category in categories]
    assert data["variants"][0]["sku"] == "WOOD-001"
    assert data["variants"][0]["inventory"]["quantity"] == 4
    assert data["images"][0]["product_variant_id"] == data["variants"][0]["id"]
    assert Product.objects.count() == ProductVariant.objects.count() == Inventory.objects.count() == 1
    assert ProductImage.objects.count() == 1

    with CaptureQueriesContext(connection) as queries:
        shown = api_client.get(f"/api/v1/admin/products/{data['id']}", HTTP_ACCEPT="application/json")
    assert shown.status_code == 200
    assert shown.json()["data"] == data
    assert len(queries) <= 4


@pytest.mark.parametrize(
    ("mutate", "field"),
    [
        (lambda payload: payload["variants"][0].update(price=-1), "variants.0.price"),
        (lambda payload: payload["variants"][0].update(price="12.50"), "variants.0.price"),
        (lambda payload: payload["variants"][0].update(width=0), "variants.0.width"),
        (
            lambda payload: payload["variants"][0].update(measurement_unit=None),
            "variants.0.measurement_unit",
        ),
        (
            lambda payload: payload["variants"][0]["inventory"].update(track_inventory=False, quantity=2),
            "variants.0.inventory.quantity",
        ),
        (
            lambda payload: payload["variants"].append({**payload["variants"][0], "sku": "WOOD-002"}),
            "variants.non_field_errors",
        ),
        (
            lambda payload: payload.update(category_ids=[999999]),
            "category_ids",
        ),
    ],
)
def test_invalid_aggregate_values_return_422(
    api_client: APIClient,
    mutate: Any,
    field: str,
) -> None:
    payload = clone_payload()
    mutate(payload)

    response = post(api_client, payload)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_FAILED"
    assert field in response.json()["error"]["fields"]
    assert Product.objects.count() == 0


def test_duplicate_slug_sku_and_image_path_return_validation_errors(api_client: APIClient) -> None:
    existing = create_aggregate()
    duplicate_sku = clone_payload()
    duplicate_sku["slug"] = "new-slug"
    sku_response = post(api_client, duplicate_sku)
    duplicate_slug = clone_payload("WOOD-002")
    duplicate_slug["slug"] = existing.slug
    slug_response = post(api_client, duplicate_slug)
    duplicate_path = clone_payload("WOOD-003")
    duplicate_path["images"].append({"path": duplicate_path["images"][0]["path"], "is_primary": False})
    path_response = post(api_client, duplicate_path)

    assert sku_response.status_code == 422
    assert "variants.0.sku" in sku_response.json()["error"]["fields"]
    assert slug_response.status_code == 422
    assert "slug" in slug_response.json()["error"]["fields"]
    assert path_response.status_code == 422
    assert "images.0.path" in path_response.json()["error"]["fields"]


def test_quote_mode_allows_null_price_and_unit_mode_requires_unit(api_client: APIClient) -> None:
    quote = clone_payload()
    quote["pricing_mode"] = "quote_required"
    quote["variants"][0].update(price=None, compare_at_price=None)
    accepted = post(api_client, quote)
    unit = clone_payload("WOOD-002")
    unit.update(pricing_mode="per_meter", pricing_unit=None)
    rejected = post(api_client, unit)

    assert accepted.status_code == 201
    assert accepted.json()["data"]["variants"][0]["price"] is None
    assert rejected.status_code == 422
    assert "pricing_unit" in rejected.json()["error"]["fields"]


def test_patch_omissions_preserve_aggregates_and_inventory(api_client: APIClient) -> None:
    product = create_aggregate()
    category = create_category()
    product.categories.add(category)
    variant = product.variants.get()
    image_ids = list(product.images.values_list("id", flat=True))

    response = patch_product(api_client, product, {"name": "Renamed"})

    assert response.status_code == 200
    product.refresh_from_db()
    variant.inventory.refresh_from_db()
    assert product.name == "Renamed"
    assert list(product.categories.values_list("id", flat=True)) == [category.pk]
    assert list(product.variants.values_list("id", flat=True)) == [variant.pk]
    assert list(product.images.values_list("id", flat=True)) == image_ids
    assert variant.inventory.quantity == 4


def test_patch_explicit_category_clear_and_inventory_update(api_client: APIClient) -> None:
    product = create_aggregate()
    product.categories.add(create_category())
    variant = product.variants.get()

    response = patch_product(
        api_client,
        product,
        {"category_ids": [], "variants": [{"id": variant.pk, "inventory": {"quantity": 9}}]},
    )

    assert response.status_code == 200, response.json()
    assert product.categories.count() == 0
    variant.inventory.refresh_from_db()
    assert variant.inventory.quantity == 9
    assert variant.inventory.low_stock_threshold == 1


def test_patch_explicit_nullable_fields_and_variant_sku_clear(api_client: APIClient) -> None:
    product = create_aggregate()
    image = product.images.get()

    response = patch_product(
        api_client,
        product,
        {
            "short_description": None,
            "images": [{"id": image.pk, "variant_sku": None, "alt_text": None}],
        },
    )

    assert response.status_code == 200, response.json()
    product.refresh_from_db()
    image.refresh_from_db()
    assert product.short_description is None
    assert image.product_variant_id is None
    assert image.alt_text is None


def test_default_variant_replacement_and_protection(api_client: APIClient) -> None:
    product = create_aggregate()
    old = product.variants.get()
    replacement = ProductVariant.objects.create(
        product=product,
        sku="WOOD-002",
        price=10_000_000,
        is_default=False,
        is_active=True,
    )

    replaced = patch_product(
        api_client,
        product,
        {"variants": [{"id": replacement.pk, "is_default": True, "is_active": True}]},
    )
    assert replaced.status_code == 200, replaced.json()
    old.refresh_from_db()
    replacement.refresh_from_db()
    assert old.is_default is False
    assert replacement.is_default is True

    for change in ({"is_default": False}, {"is_active": False}):
        rejected = patch_product(
            api_client,
            product,
            {"variants": [{"id": replacement.pk, **change}]},
        )
        assert rejected.status_code == 422
        replacement.refresh_from_db()
        assert replacement.is_default is True
        assert replacement.is_active is True


def test_cross_product_variant_and_image_ownership(api_client: APIClient) -> None:
    first = create_aggregate("WOOD-A")
    second = create_aggregate("WOOD-B")
    foreign_variant = first.variants.get()
    foreign_image = first.images.get()

    variant_response = patch_product(
        api_client,
        second,
        {"variants": [{"id": foreign_variant.pk, "color": "Black"}]},
    )
    image_variant_response = patch_product(
        api_client,
        second,
        {
            "images": [
                {
                    "path": "products/foreign.webp",
                    "product_variant_id": foreign_variant.pk,
                    "is_primary": False,
                }
            ]
        },
    )
    image_id_response = patch_product(
        api_client,
        second,
        {"images": [{"id": foreign_image.pk, "alt_text": "bad"}]},
    )

    assert variant_response.status_code == 422
    assert "variants.0.id" in variant_response.json()["error"]["fields"]
    assert image_variant_response.status_code == 422
    assert "images.0.product_variant_id" in image_variant_response.json()["error"]["fields"]
    assert image_id_response.status_code == 422
    assert "images.0.id" in image_id_response.json()["error"]["fields"]
    foreign_variant.refresh_from_db()
    foreign_image.refresh_from_db()
    assert foreign_variant.color is None
    assert foreign_image.alt_text is None


def test_missing_product_and_wrong_method_use_safe_envelopes(api_client: APIClient) -> None:
    missing = api_client.get("/api/v1/admin/products/999999", HTTP_ACCEPT="application/json")
    method = api_client.delete("/api/v1/admin/products/999999", HTTP_ACCEPT="application/json")

    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "NOT_FOUND"
    assert method.status_code == 405
    assert method.json()["error"]["code"] == "METHOD_NOT_ALLOWED"


def test_database_conflict_is_safe_and_transaction_rolls_back(
    api_client: APIClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = ProductWriter._write_images

    def fail_nested(*args: Any, **kwargs: Any) -> None:
        raise IntegrityError("constraint and SQL details")

    monkeypatch.setattr(ProductWriter, "_write_images", fail_nested)
    response = post(api_client, clone_payload())
    monkeypatch.setattr(ProductWriter, "_write_images", original)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "PRODUCT_WRITE_CONFLICT"
    assert "constraint" not in str(response.json())
    assert Product.objects.count() == ProductVariant.objects.count() == Inventory.objects.count() == 0


def test_unknown_exception_returns_generic_500(api_client: APIClient) -> None:
    api_client.raise_request_exception = False
    with patch("apps.catalog.api.views.ProductWriter.create", side_effect=RuntimeError("secret path /tmp/x")):
        response = post(api_client, clone_payload())

    assert response.status_code == 500
    assert response.json()["error"]["code"] == "INTERNAL_ERROR"
    assert "secret path" not in str(response.json())
