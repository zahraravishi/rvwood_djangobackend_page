from collections import Counter
from typing import Any

from rest_framework import serializers

from apps.inventory.models import Inventory

from .models import (
    Category,
    FulfillmentType,
    PricingMode,
    Product,
    ProductVariant,
)


class ProductAggregateValidator:
    def __init__(self, *, product: Product | None, creating: bool) -> None:
        self.product = product
        self.creating = creating

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        errors: dict[str, Any] = {}
        self._validate_product(attrs, errors)
        if self.creating or "variants" in attrs or "pricing_mode" in attrs:
            variant_errors = self._validate_variants(attrs.get("variants", []), self._pricing_mode(attrs))
            if variant_errors:
                errors["variants"] = variant_errors
        if "images" in attrs:
            image_errors = self._validate_images(attrs["images"], attrs.get("variants", []))
            if image_errors:
                errors["images"] = image_errors
        if errors:
            raise serializers.ValidationError(errors)
        return attrs

    def _pricing_mode(self, attrs: dict[str, Any]) -> str:
        return str(attrs.get("pricing_mode", getattr(self.product, "pricing_mode", "")))

    def _validate_product(self, attrs: dict[str, Any], errors: dict[str, Any]) -> None:
        pricing_mode = self._pricing_mode(attrs)
        pricing_unit = attrs.get("pricing_unit", getattr(self.product, "pricing_unit", None))
        fulfillment = attrs.get("fulfillment_type", getattr(self.product, "fulfillment_type", None))
        custom_enabled = attrs.get("custom_order_enabled", getattr(self.product, "custom_order_enabled", False))
        dimensions_enabled = attrs.get(
            "customizable_dimensions",
            getattr(self.product, "customizable_dimensions", False),
        )
        lead_time = attrs.get(
            "production_lead_time_days",
            getattr(self.product, "production_lead_time_days", None),
        )
        if (
            pricing_mode in {PricingMode.PER_UNIT, PricingMode.PER_METER, PricingMode.PER_SQUARE_METER}
            and pricing_unit is None
        ):
            errors["pricing_unit"] = ["A pricing unit is required for unit-based pricing."]
        if fulfillment == FulfillmentType.MADE_TO_ORDER and lead_time is None:
            errors["production_lead_time_days"] = ["A production lead time is required for made-to-order products."]
        if dimensions_enabled and not custom_enabled:
            errors["customizable_dimensions"] = ["Custom dimensions require custom ordering to be enabled."]

        slug = attrs.get("slug")
        if slug:
            query = Product.objects.filter(slug=slug)
            if self.product is not None:
                query = query.exclude(pk=self.product.pk)
            if query.exists():
                errors["slug"] = ["The slug has already been taken."]

        if "category_ids" in attrs:
            category_ids = attrs["category_ids"]
            if len(category_ids) != len(set(category_ids)):
                errors["category_ids"] = ["Category IDs must be distinct."]
            elif Category.objects.filter(id__in=category_ids).count() != len(category_ids):
                errors["category_ids"] = ["One or more selected categories are invalid."]

    def _existing_variants(self) -> dict[int, ProductVariant]:
        if self.product is None:
            return {}
        return {variant.id: variant for variant in self.product.variants.all()}

    def _validate_variants(self, supplied: list[dict[str, Any]], pricing_mode: str) -> dict[Any, Any]:
        existing = self._existing_variants()
        final: dict[int | str, dict[str, Any]] = {
            key: {
                "default": variant.is_default,
                "active": variant.is_active,
                "price": variant.price,
            }
            for key, variant in existing.items()
        }
        errors: dict[Any, Any] = {}
        if self.creating and not supplied:
            errors.setdefault("non_field_errors", []).append("At least one variant is required.")
        if sum(item.get("is_default") is True for item in supplied) > 1:
            errors.setdefault("non_field_errors", []).append("Only one supplied variant may become the default.")

        payload_skus = [item["sku"] for item in supplied if isinstance(item.get("sku"), str)]
        duplicate_skus = {sku for sku, count in Counter(payload_skus).items() if count > 1}
        current_ids = [int(item["id"]) for item in supplied if "id" in item and int(item["id"]) in existing]
        conflicting_skus = set(
            ProductVariant.objects.filter(sku__in=payload_skus)
            .exclude(pk__in=current_ids)
            .values_list("sku", flat=True)
        )

        for index, item in enumerate(supplied):
            item_errors: dict[str, Any] = {}
            item_id = item.get("id")
            current = existing.get(item_id) if isinstance(item_id, int) else None
            if "id" in item and current is None:
                item_errors["id"] = ["The selected variant does not belong to this product."]
            is_new = current is None
            if is_new and "sku" not in item:
                item_errors["sku"] = ["A SKU is required for a new variant."]
            if self.creating and is_new:
                if "is_default" not in item:
                    item_errors["is_default"] = ["This field is required."]
                if "is_active" not in item:
                    item_errors["is_active"] = ["This field is required."]

            sku = item.get("sku", getattr(current, "sku", None))
            if sku in duplicate_skus or sku in conflicting_skus:
                item_errors["sku"] = ["The SKU has already been taken."]

            dimensions = {
                field: item.get(field, getattr(current, field, None))
                for field in ("thickness", "width", "height", "depth")
            }
            measurement_unit = item.get(
                "measurement_unit",
                getattr(current, "measurement_unit", None),
            )
            if any(value is not None for value in dimensions.values()) and measurement_unit is None:
                item_errors["measurement_unit"] = ["A measurement unit is required when dimensions are supplied."]

            price = item.get("price", getattr(current, "price", None))
            if pricing_mode != PricingMode.QUOTE_REQUIRED and price is None:
                item_errors["price"] = ["A price in Iranian toman is required for this pricing mode."]
            compare_at = item.get(
                "compare_at_price",
                getattr(current, "compare_at_price", None),
            )
            if compare_at is not None and (price is None or compare_at <= price):
                item_errors["compare_at_price"] = ["The compare-at price must be greater than the price."]

            inventory_data = item.get("inventory")
            if isinstance(inventory_data, dict):
                current_inventory = self._inventory_for(current)
                tracked = inventory_data.get(
                    "track_inventory",
                    getattr(current_inventory, "track_inventory", True),
                )
                quantity = inventory_data.get("quantity", getattr(current_inventory, "quantity", 0))
                reserved = getattr(current_inventory, "reserved_quantity", 0)
                if tracked is False and (quantity != 0 or reserved != 0):
                    item_errors["inventory"] = {
                        "quantity": ["Quantity must be zero when inventory tracking is disabled."]
                    }

            key: int | str = current.id if current is not None else f"new-{index}"
            if item.get("is_default") is True:
                for state in final.values():
                    state["default"] = False
            old = final.get(key, {"default": False, "active": True, "price": None})
            final[key] = {
                "default": item.get("is_default", old["default"]),
                "active": item.get("is_active", old["active"]),
                "price": price,
            }
            if item_errors:
                errors[index] = item_errors

        if pricing_mode != PricingMode.QUOTE_REQUIRED and any(state["price"] is None for state in final.values()):
            errors.setdefault("non_field_errors", []).append(
                "Every variant requires an integer Toman price for this pricing mode."
            )
        if sum(state["default"] is True and state["active"] is True for state in final.values()) != 1:
            errors.setdefault("non_field_errors", []).append(
                "The product must have exactly one active default variant."
            )
        return errors

    @staticmethod
    def _inventory_for(variant: ProductVariant | None) -> Inventory | None:
        if variant is None:
            return None
        try:
            return variant.inventory
        except Inventory.DoesNotExist:
            return None

    def _validate_images(
        self,
        images: list[dict[str, Any]],
        variants: list[dict[str, Any]],
    ) -> dict[Any, Any]:
        existing = {image.id: image for image in self.product.images.all()} if self.product else {}
        variant_ids = set(self.product.variants.values_list("id", flat=True)) if self.product else set()
        valid_skus = set(self.product.variants.values_list("sku", flat=True)) if self.product else set()
        valid_skus.update(item["sku"] for item in variants if isinstance(item.get("sku"), str))
        errors: dict[Any, Any] = {}

        supplied_ids = [item["id"] for item in images if "id" in item]
        duplicate_ids = {value for value, count in Counter(supplied_ids).items() if count > 1}
        supplied_paths = [item["path"] for item in images if isinstance(item.get("path"), str)]
        duplicate_paths = {value for value, count in Counter(supplied_paths).items() if count > 1}
        replacing_primary = any(item.get("is_primary") is True for item in images)
        primary_count = 0 if replacing_primary else sum(image.is_primary for image in existing.values())

        for index, item in enumerate(images):
            item_id = item.get("id")
            current = existing.get(item_id) if isinstance(item_id, int) else None
            item_errors: dict[str, list[str]] = {}
            if item.get("id") in duplicate_ids:
                item_errors["id"] = ["Each image may be supplied only once."]
            if "id" in item and current is None:
                item_errors["id"] = ["The selected image does not belong to this product."]
            if current is None and "path" not in item:
                item_errors["path"] = ["A path is required for a new image."]
            if self.creating and current is None and "is_primary" not in item:
                item_errors["is_primary"] = ["This field is required."]

            path = item.get("path", getattr(current, "path", None))
            if path in duplicate_paths:
                item_errors["path"] = ["Image paths must be distinct."]
            elif path and self.product is not None:
                path_query = self.product.images.filter(path=path)
                if current is not None:
                    path_query = path_query.exclude(pk=current.pk)
                if path_query.exists():
                    item_errors["path"] = ["The image path has already been used for this product."]

            if not replacing_primary and current is not None and current.is_primary:
                primary_count -= 1
            if item.get("is_primary", bool(current and current.is_primary)):
                primary_count += 1
            if item.get("product_variant_id") is not None and item["product_variant_id"] not in variant_ids:
                item_errors["product_variant_id"] = ["The selected variant does not belong to this product."]
            if item.get("variant_sku") is not None and item["variant_sku"] not in valid_skus:
                item_errors["variant_sku"] = ["The image variant SKU must belong to this product."]
            if item_errors:
                errors[index] = item_errors

        if primary_count > 1:
            errors.setdefault("non_field_errors", []).append("Only one primary image is allowed per product.")
        return errors
