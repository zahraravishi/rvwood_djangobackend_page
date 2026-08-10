from typing import Any

from django.db import IntegrityError, transaction

from apps.core.domain import DomainConflictError
from apps.inventory.models import Inventory

from ..models import CategoryProduct, Product, ProductImage, ProductVariant
from ..selectors import get_product_for_edit

PRODUCT_FIELDS = (
    "name",
    "slug",
    "short_description",
    "description",
    "technical_specifications",
    "care_instructions",
    "installation_notes",
    "pricing_mode",
    "pricing_unit",
    "fulfillment_type",
    "custom_order_enabled",
    "customizable_dimensions",
    "production_lead_time_days",
    "is_active",
    "is_featured",
    "status",
    "published_at",
    "sort_order",
    "seo_title",
    "seo_description",
)
VARIANT_FIELDS = (
    "name",
    "sku",
    "attributes",
    "material",
    "color",
    "finish",
    "thickness",
    "width",
    "height",
    "depth",
    "measurement_unit",
    "price",
    "compare_at_price",
    "is_default",
    "is_active",
    "sort_order",
)
INVENTORY_FIELDS = ("track_inventory", "quantity", "low_stock_threshold", "allow_backorder")
IMAGE_FIELDS = ("path", "alt_text", "sort_order", "is_primary")


class ProductWriter:
    def create(self, data: dict[str, Any]) -> Product:
        try:
            with transaction.atomic():
                product = Product.objects.create(**self._only(data, PRODUCT_FIELDS))
                if "category_ids" in data:
                    self._sync_categories(product, data["category_ids"])
                variants = self._write_variants(product, data["variants"])
                if "images" in data:
                    self._write_images(product, data["images"], variants)
                self._assert_default_variant(product)
                product_id = product.pk
        except IntegrityError as error:
            raise self._write_conflict() from error
        return get_product_for_edit(product_id)

    def update(self, product: Product, data: dict[str, Any]) -> Product:
        try:
            with transaction.atomic():
                locked = Product.objects.select_for_update().get(pk=product.pk)
                product_fields = self._only(data, PRODUCT_FIELDS)
                if product_fields:
                    for key, value in product_fields.items():
                        setattr(locked, key, value)
                    locked.save(update_fields=[*product_fields, "updated_at"])
                if "category_ids" in data:
                    self._sync_categories(locked, data["category_ids"])
                variants = self._write_variants(locked, data["variants"]) if "variants" in data else {}
                if "images" in data:
                    self._write_images(locked, data["images"], variants)
                self._assert_default_variant(locked)
                product_id = locked.pk
        except IntegrityError as error:
            raise self._write_conflict() from error
        return get_product_for_edit(product_id)

    @staticmethod
    def _sync_categories(product: Product, category_ids: list[int]) -> None:
        CategoryProduct.objects.filter(product=product).exclude(category_id__in=category_ids).delete()
        existing = set(
            CategoryProduct.objects.filter(product=product, category_id__in=category_ids).values_list(
                "category_id",
                flat=True,
            )
        )
        CategoryProduct.objects.bulk_create(
            [
                CategoryProduct(product=product, category_id=category_id)
                for category_id in category_ids
                if category_id not in existing
            ]
        )

    def _write_variants(
        self,
        product: Product,
        variants: list[dict[str, Any]],
    ) -> dict[str, ProductVariant]:
        by_sku: dict[str, ProductVariant] = {}
        for data in variants:
            if "id" in data:
                try:
                    variant = product.variants.select_for_update().get(pk=data["id"])
                except ProductVariant.DoesNotExist as error:
                    raise DomainConflictError(
                        "VARIANT_OWNERSHIP_MISMATCH",
                        "The variant must belong to this product.",
                        {"variants": ["invalid_variant"]},
                    ) from error
            else:
                variant = ProductVariant(product=product)
            if data.get("is_default") is True:
                product.variants.filter(is_default=True).exclude(pk=variant.pk).update(is_default=False)
            for key, value in self._only(data, VARIANT_FIELDS).items():
                setattr(variant, key, value)
            variant.product = product
            variant.save()
            inventory_data = data.get("inventory")
            if isinstance(inventory_data, dict):
                Inventory.objects.update_or_create(
                    product_variant=variant,
                    defaults=self._only(inventory_data, INVENTORY_FIELDS),
                )
            by_sku[variant.sku] = variant
        return by_sku

    def _write_images(
        self,
        product: Product,
        images: list[dict[str, Any]],
        variants: dict[str, ProductVariant],
    ) -> None:
        for data in images:
            if "id" in data:
                try:
                    image = product.images.select_for_update().get(pk=data["id"])
                except ProductImage.DoesNotExist as error:
                    raise DomainConflictError(
                        "IMAGE_OWNERSHIP_MISMATCH",
                        "The image must belong to this product.",
                        {"images": ["invalid_image"]},
                    ) from error
            else:
                image = ProductImage(product=product)
            if data.get("is_primary") is True:
                product.images.filter(is_primary=True).exclude(pk=image.pk).update(is_primary=False)

            variant_id = data.get("product_variant_id")
            if "variant_sku" in data:
                if data["variant_sku"] is None:
                    variant_id = None
                else:
                    variant = (
                        variants.get(data["variant_sku"]) or product.variants.filter(sku=data["variant_sku"]).first()
                    )
                    variant_id = variant.pk if variant else None
            if variant_id is not None and not product.variants.filter(pk=variant_id).exists():
                raise DomainConflictError(
                    "VARIANT_OWNERSHIP_MISMATCH",
                    "The image variant must belong to this product.",
                    {"images": ["invalid_variant"]},
                )
            for key, value in self._only(data, IMAGE_FIELDS).items():
                setattr(image, key, value)
            if "product_variant_id" in data or "variant_sku" in data:
                image.product_variant_id = variant_id
            image.product = product
            image.save()

    @staticmethod
    def _assert_default_variant(product: Product) -> None:
        if product.variants.filter(is_default=True, is_active=True).count() != 1:
            raise DomainConflictError(
                "DEFAULT_VARIANT_REQUIRED",
                "The product must have exactly one active default variant.",
                {"variants": ["invalid_default"]},
            )

    @staticmethod
    def _only(data: dict[str, Any], fields: tuple[str, ...]) -> dict[str, Any]:
        return {key: data[key] for key in fields if key in data}

    @staticmethod
    def _write_conflict() -> DomainConflictError:
        return DomainConflictError(
            "PRODUCT_WRITE_CONFLICT",
            "The product could not be saved because its data conflicts with an existing record.",
        )
