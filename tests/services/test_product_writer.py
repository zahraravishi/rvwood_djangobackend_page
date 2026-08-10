from typing import Any

import pytest
from django.db import IntegrityError

from apps.catalog.api.serializers import StoreProductSerializer
from apps.catalog.models import Product, ProductVariant
from apps.catalog.services.product_writer import ProductWriter
from apps.core.domain import DomainConflictError
from apps.inventory.models import Inventory
from tests.factories import clone_payload, create_aggregate

pytestmark = pytest.mark.django_db


def validated_payload() -> dict[str, Any]:
    serializer = StoreProductSerializer(data=clone_payload())
    serializer.is_valid(raise_exception=True)
    return dict(serializer.validated_data)


def test_writer_rolls_back_every_nested_record(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail_images(*args: Any, **kwargs: Any) -> None:
        raise IntegrityError("forced nested failure")

    monkeypatch.setattr(ProductWriter, "_write_images", fail_images)

    with pytest.raises(DomainConflictError, match="could not be saved"):
        ProductWriter().create(validated_payload())

    assert Product.objects.count() == 0
    assert ProductVariant.objects.count() == 0
    assert Inventory.objects.count() == 0


def test_writer_enforces_variant_ownership_when_called_without_http_validation() -> None:
    first = create_aggregate("WOOD-A")
    second = create_aggregate("WOOD-B")
    foreign_variant = first.variants.get()

    with pytest.raises(DomainConflictError) as captured:
        ProductWriter().update(second, {"variants": [{"id": foreign_variant.pk, "price": 1}]})

    assert captured.value.code == "VARIANT_OWNERSHIP_MISMATCH"
    foreign_variant.refresh_from_db()
    assert foreign_variant.price == 12_000_000
