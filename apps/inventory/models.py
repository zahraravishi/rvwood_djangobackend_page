from django.db import models
from django.db.models import F, Q

from apps.catalog.models import ProductVariant
from apps.core.models import TimeStampedModel


class Inventory(TimeStampedModel):
    product_variant = models.OneToOneField(
        ProductVariant,
        primary_key=True,
        on_delete=models.CASCADE,
        related_name="inventory",
    )
    track_inventory = models.BooleanField(default=True)
    quantity = models.PositiveIntegerField(default=0)
    reserved_quantity = models.PositiveIntegerField(default=0)
    low_stock_threshold = models.PositiveIntegerField(default=0)
    allow_backorder = models.BooleanField(default=False)

    class Meta(TimeStampedModel.Meta):
        db_table = "inventories"
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(quantity__gte=0, reserved_quantity__gte=0, low_stock_threshold__gte=0)
                    & (
                        (Q(track_inventory=True) & Q(reserved_quantity__lte=F("quantity")))
                        | Q(track_inventory=False, quantity=0, reserved_quantity=0)
                    )
                ),
                name="inventories_quantity_bounds",
            )
        ]

    def __str__(self) -> str:
        return f"Inventory({self.product_variant_id})"
