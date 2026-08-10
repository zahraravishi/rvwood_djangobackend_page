from decimal import Decimal
from typing import Any

from rest_framework import serializers

from apps.core.validators import BoundedJsonObjectField
from apps.inventory.models import Inventory

from ..models import (
    Category,
    FulfillmentType,
    MeasurementUnit,
    PricingMode,
    PricingUnit,
    Product,
    ProductImage,
    ProductVariant,
)
from ..validators import ProductAggregateValidator


class InventoryWriteSerializer(serializers.Serializer[Any]):
    track_inventory = serializers.BooleanField(required=False)
    quantity = serializers.IntegerField(required=False, min_value=0)
    low_stock_threshold = serializers.IntegerField(required=False, min_value=0)
    allow_backorder = serializers.BooleanField(required=False)


class VariantWriteSerializer(serializers.Serializer[Any]):
    id = serializers.IntegerField(required=False, min_value=1)
    name = serializers.CharField(required=False, allow_null=True, allow_blank=True, max_length=160)
    sku = serializers.CharField(required=False, max_length=80)
    attributes = BoundedJsonObjectField(required=False, allow_null=True)
    material = serializers.CharField(required=False, allow_null=True, allow_blank=True, max_length=160)
    color = serializers.CharField(required=False, allow_null=True, allow_blank=True, max_length=100)
    finish = serializers.CharField(required=False, allow_null=True, allow_blank=True, max_length=160)
    thickness = serializers.DecimalField(
        required=False,
        allow_null=True,
        max_digits=10,
        decimal_places=2,
        min_value=Decimal("0.01"),
    )
    width = serializers.DecimalField(
        required=False,
        allow_null=True,
        max_digits=10,
        decimal_places=2,
        min_value=Decimal("0.01"),
    )
    height = serializers.DecimalField(
        required=False,
        allow_null=True,
        max_digits=10,
        decimal_places=2,
        min_value=Decimal("0.01"),
    )
    depth = serializers.DecimalField(
        required=False,
        allow_null=True,
        max_digits=10,
        decimal_places=2,
        min_value=Decimal("0.01"),
    )
    measurement_unit = serializers.ChoiceField(required=False, allow_null=True, choices=MeasurementUnit.choices)
    price = serializers.IntegerField(required=False, allow_null=True, min_value=0)
    compare_at_price = serializers.IntegerField(required=False, allow_null=True, min_value=0)
    is_default = serializers.BooleanField(required=False)
    is_active = serializers.BooleanField(required=False)
    sort_order = serializers.IntegerField(required=False, min_value=0)
    inventory = InventoryWriteSerializer(required=False, allow_null=True)


class ImageWriteSerializer(serializers.Serializer[Any]):
    id = serializers.IntegerField(required=False, min_value=1)
    product_variant_id = serializers.IntegerField(required=False, allow_null=True, min_value=1)
    variant_sku = serializers.CharField(required=False, allow_null=True, max_length=80)
    path = serializers.CharField(required=False, max_length=255)
    alt_text = serializers.CharField(required=False, allow_null=True, allow_blank=True, max_length=255)
    sort_order = serializers.IntegerField(required=False, min_value=0)
    is_primary = serializers.BooleanField(required=False)


class ProductPayloadSerializer(serializers.Serializer[Any]):
    creating = False

    name = serializers.CharField(required=False, max_length=200)
    slug = serializers.CharField(required=False, max_length=220)
    short_description = serializers.CharField(required=False, allow_null=True, allow_blank=True, max_length=2000)
    description = serializers.CharField(required=False, allow_null=True, allow_blank=True, max_length=50000)
    technical_specifications = BoundedJsonObjectField(required=False, allow_null=True)
    care_instructions = serializers.CharField(required=False, allow_null=True, allow_blank=True, max_length=10000)
    installation_notes = serializers.CharField(required=False, allow_null=True, allow_blank=True, max_length=10000)
    pricing_mode = serializers.ChoiceField(required=False, choices=PricingMode.choices)
    pricing_unit = serializers.ChoiceField(required=False, allow_null=True, choices=PricingUnit.choices)
    fulfillment_type = serializers.ChoiceField(required=False, choices=FulfillmentType.choices)
    custom_order_enabled = serializers.BooleanField(required=False)
    customizable_dimensions = serializers.BooleanField(required=False)
    production_lead_time_days = serializers.IntegerField(required=False, allow_null=True, min_value=1, max_value=730)
    is_active = serializers.BooleanField(required=False)
    is_featured = serializers.BooleanField(required=False)
    status = serializers.ChoiceField(required=False, choices=[("draft", "Draft"), ("published", "Published")])
    published_at = serializers.DateTimeField(required=False, allow_null=True)
    sort_order = serializers.IntegerField(required=False, min_value=0)
    seo_title = serializers.CharField(required=False, allow_null=True, allow_blank=True, max_length=70)
    seo_description = serializers.CharField(required=False, allow_null=True, allow_blank=True, max_length=170)
    category_ids = serializers.ListField(
        required=False,
        max_length=20,
        child=serializers.IntegerField(min_value=1),
    )
    variants = VariantWriteSerializer(required=False, many=True)
    images = ImageWriteSerializer(required=False, many=True)

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        if len(attrs.get("variants", [])) > 100:
            raise serializers.ValidationError({"variants": ["At most 100 variants may be supplied."]})
        if len(attrs.get("images", [])) > 50:
            raise serializers.ValidationError({"images": ["At most 50 images may be supplied."]})
        validator = ProductAggregateValidator(
            product=self.instance if isinstance(self.instance, Product) else None,
            creating=self.creating,
        )
        return validator.validate(attrs)


class StoreProductSerializer(ProductPayloadSerializer):
    creating = True
    required_fields = (
        "name",
        "slug",
        "pricing_mode",
        "fulfillment_type",
        "custom_order_enabled",
        "customizable_dimensions",
        "is_active",
        "is_featured",
        "status",
        "variants",
    )

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        for field_name in self.required_fields:
            self.fields[field_name].required = True


class UpdateProductSerializer(ProductPayloadSerializer):
    pass


class CategorySummarySerializer(serializers.ModelSerializer[Category]):
    class Meta:
        model = Category
        fields = ("id", "name", "slug")


class InventoryReadSerializer(serializers.ModelSerializer[Inventory]):
    class Meta:
        model = Inventory
        fields = (
            "track_inventory",
            "quantity",
            "reserved_quantity",
            "low_stock_threshold",
            "allow_backorder",
        )


class ProductVariantReadSerializer(serializers.ModelSerializer[ProductVariant]):
    inventory = InventoryReadSerializer(allow_null=True, read_only=True)

    class Meta:
        model = ProductVariant
        fields = (
            "id",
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
            "inventory",
        )


class ProductImageReadSerializer(serializers.ModelSerializer[ProductImage]):
    class Meta:
        model = ProductImage
        fields = ("id", "product_variant_id", "path", "alt_text", "sort_order", "is_primary")


class ProductDetailSerializer(serializers.ModelSerializer[Product]):
    categories = CategorySummarySerializer(many=True, read_only=True)
    variants = ProductVariantReadSerializer(many=True, read_only=True)
    images = ProductImageReadSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = (
            "id",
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
            "categories",
            "variants",
            "images",
        )
