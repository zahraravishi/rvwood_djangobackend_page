from django.db.models import Prefetch, QuerySet
from django.shortcuts import get_object_or_404

from .models import Product, ProductImage, ProductVariant


def product_edit_queryset() -> QuerySet[Product]:
    variants = ProductVariant.objects.select_related("inventory").order_by("sort_order", "id")
    images = ProductImage.objects.order_by("sort_order", "id")
    return Product.objects.prefetch_related(
        "categories",
        Prefetch("variants", queryset=variants),
        Prefetch("images", queryset=images),
    )


def get_product_for_edit(product_id: int) -> Product:
    return get_object_or_404(product_edit_queryset(), pk=product_id)
