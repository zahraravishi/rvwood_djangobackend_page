from django.conf import settings
from django.db import models
from django.db.models import F, Q

from apps.core.enums import PublicationStatus
from apps.core.models import TimeStampedModel


class PricingMode(models.TextChoices):
    FIXED = "fixed"
    STARTING_FROM = "starting_from"
    PER_UNIT = "per_unit"
    PER_METER = "per_meter"
    PER_SQUARE_METER = "per_square_meter"
    QUOTE_REQUIRED = "quote_required"


class PricingUnit(models.TextChoices):
    PIECE = "piece"
    METER = "meter"
    LINEAR_METER = "linear_meter"
    SQUARE_METER = "square_meter"


class FulfillmentType(models.TextChoices):
    READY_MADE = "ready_made"
    MADE_TO_ORDER = "made_to_order"


class MeasurementUnit(models.TextChoices):
    MILLIMETER = "millimeter"
    CENTIMETER = "centimeter"
    METER = "meter"


class Category(TimeStampedModel):
    parent = models.ForeignKey("self", null=True, blank=True, on_delete=models.SET_NULL, related_name="children")
    name = models.CharField(max_length=160)
    slug = models.CharField(max_length=180, unique=True)
    description = models.TextField(null=True, blank=True)
    image = models.CharField(max_length=255, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta(TimeStampedModel.Meta):
        db_table = "categories"

    def __str__(self) -> str:
        return self.name


class Product(TimeStampedModel):
    name = models.CharField(max_length=200)
    slug = models.CharField(max_length=220, unique=True)
    short_description = models.TextField(null=True, blank=True)
    description = models.TextField(null=True, blank=True)
    technical_specifications = models.JSONField(null=True, blank=True)
    care_instructions = models.TextField(null=True, blank=True)
    installation_notes = models.TextField(null=True, blank=True)
    pricing_mode = models.CharField(max_length=30, choices=PricingMode.choices)
    pricing_unit = models.CharField(max_length=30, choices=PricingUnit.choices, null=True, blank=True)
    fulfillment_type = models.CharField(
        max_length=30,
        choices=FulfillmentType.choices,
        default=FulfillmentType.READY_MADE,
    )
    custom_order_enabled = models.BooleanField(default=False)
    customizable_dimensions = models.BooleanField(default=False)
    production_lead_time_days = models.PositiveSmallIntegerField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=PublicationStatus.choices, default=PublicationStatus.DRAFT)
    published_at = models.DateTimeField(null=True, blank=True)
    sort_order = models.PositiveIntegerField(default=0)
    seo_title = models.CharField(max_length=70, null=True, blank=True)
    seo_description = models.CharField(max_length=170, null=True, blank=True)
    categories = models.ManyToManyField(Category, through="CategoryProduct", related_name="products")  # type: ignore[var-annotated]

    class Meta(TimeStampedModel.Meta):
        db_table = "products"
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(
                        pricing_mode__in=[
                            PricingMode.PER_UNIT,
                            PricingMode.PER_METER,
                            PricingMode.PER_SQUARE_METER,
                        ],
                        pricing_unit__isnull=False,
                    )
                    | Q(
                        pricing_mode__in=[
                            PricingMode.FIXED,
                            PricingMode.STARTING_FROM,
                            PricingMode.QUOTE_REQUIRED,
                        ]
                    )
                ),
                name="products_pricing_unit_matches_mode",
            )
        ]

    def __str__(self) -> str:
        return self.name


class CategoryProduct(models.Model):
    pk = models.CompositePrimaryKey("category_id", "product_id")
    category = models.ForeignKey(Category, db_column="category_id", on_delete=models.RESTRICT)
    product = models.ForeignKey(Product, db_column="product_id", on_delete=models.CASCADE)

    class Meta:
        managed = settings.LEGACY_SCHEMA_MANAGED
        db_table = "category_product"


class ProductVariant(TimeStampedModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="variants")
    name = models.CharField(max_length=160, null=True, blank=True)
    sku = models.CharField(max_length=80, unique=True)
    attributes = models.JSONField(null=True, blank=True)
    material = models.CharField(max_length=160, null=True, blank=True)
    color = models.CharField(max_length=100, null=True, blank=True)
    finish = models.CharField(max_length=160, null=True, blank=True)
    thickness = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    width = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    height = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    depth = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    measurement_unit = models.CharField(max_length=20, choices=MeasurementUnit.choices, null=True, blank=True)
    price = models.PositiveBigIntegerField(null=True, blank=True)
    compare_at_price = models.PositiveBigIntegerField(null=True, blank=True)
    is_default = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta(TimeStampedModel.Meta):
        db_table = "product_variants"
        ordering = ("sort_order", "id")
        constraints = [
            models.UniqueConstraint(
                fields=("product",),
                condition=Q(is_default=True),
                name="product_variants_one_default",
            ),
            models.CheckConstraint(
                condition=(
                    Q(compare_at_price__isnull=True) | (Q(price__isnull=False) & Q(compare_at_price__gt=F("price")))
                ),
                name="product_variants_price_order",
            ),
            models.CheckConstraint(
                condition=(
                    Q(thickness__isnull=True, width__isnull=True, height__isnull=True, depth__isnull=True)
                    | Q(measurement_unit__isnull=False)
                ),
                name="product_variants_dimension_unit",
            ),
        ]

    def __str__(self) -> str:
        return self.sku


class ProductImage(TimeStampedModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    product_variant = models.ForeignKey(
        ProductVariant,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="images",
    )
    path = models.CharField(max_length=255)
    alt_text = models.CharField(max_length=255, null=True, blank=True)
    sort_order = models.PositiveIntegerField(default=0)
    is_primary = models.BooleanField(default=False)

    class Meta(TimeStampedModel.Meta):
        db_table = "product_images"
        ordering = ("sort_order", "id")
        constraints = [
            models.UniqueConstraint(
                fields=("product", "path"),
                name="product_images_product_id_path_unique",
            ),
            models.UniqueConstraint(
                fields=("product",),
                condition=Q(is_primary=True),
                name="product_images_one_primary",
            ),
        ]

    def __str__(self) -> str:
        return self.path
