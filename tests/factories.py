from copy import deepcopy
from typing import Any

from apps.catalog.models import Category, Product, ProductImage, ProductVariant
from apps.inventory.models import Inventory


def product_payload(sku: str = "WOOD-001") -> dict[str, Any]:
    return {
        "name": "Oak cabinet",
        "slug": f"oak-cabinet-{sku.lower()}",
        "short_description": "Solid oak",
        "technical_specifications": {"wood": "oak", "details": {"origin": "Iran"}},
        "pricing_mode": "fixed",
        "pricing_unit": None,
        "fulfillment_type": "ready_made",
        "custom_order_enabled": False,
        "customizable_dimensions": False,
        "production_lead_time_days": None,
        "is_active": True,
        "is_featured": False,
        "status": "draft",
        "variants": [
            {
                "sku": sku,
                "material": "Oak",
                "width": "100.00",
                "measurement_unit": "centimeter",
                "price": 12_000_000,
                "compare_at_price": 13_000_000,
                "is_default": True,
                "is_active": True,
                "inventory": {
                    "track_inventory": True,
                    "quantity": 4,
                    "low_stock_threshold": 1,
                    "allow_backorder": False,
                },
            }
        ],
        "images": [
            {
                "variant_sku": sku,
                "path": f"products/{sku}.webp",
                "alt_text": "Oak",
                "is_primary": True,
            }
        ],
    }


def clone_payload(sku: str = "WOOD-001") -> dict[str, Any]:
    return deepcopy(product_payload(sku))


def create_aggregate(sku: str = "WOOD-001") -> Product:
    product = Product.objects.create(
        name="Oak cabinet",
        slug=f"existing-{sku.lower()}",
        pricing_mode="fixed",
        fulfillment_type="ready_made",
        custom_order_enabled=False,
        customizable_dimensions=False,
        is_active=True,
        is_featured=False,
        status="draft",
    )
    variant = ProductVariant.objects.create(
        product=product,
        sku=sku,
        price=12_000_000,
        is_default=True,
        is_active=True,
    )
    Inventory.objects.create(product_variant=variant, quantity=4, low_stock_threshold=1)
    ProductImage.objects.create(
        product=product,
        product_variant=variant,
        path=f"products/{sku}.webp",
        is_primary=True,
    )
    return product


def create_category(slug: str = "cabinetry") -> Category:
    return Category.objects.create(name=slug.title(), slug=slug)
