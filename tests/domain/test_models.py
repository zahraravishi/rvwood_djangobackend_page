import pytest
from django.db import models

from apps.catalog.models import (
    CategoryProduct,
    Product,
    ProductImage,
    ProductVariant,
)
from apps.content.models import BlogPost
from apps.inventory.models import Inventory
from apps.projects.models import ProductProject, Project, ProjectImage

pytestmark = pytest.mark.django_db


def test_approved_step_one_tables_are_mapped() -> None:
    assert Product._meta.db_table == "products"
    assert ProductVariant._meta.db_table == "product_variants"
    assert Inventory._meta.db_table == "inventories"
    assert ProductImage._meta.db_table == "product_images"
    assert Project._meta.db_table == "projects"
    assert ProjectImage._meta.db_table == "project_images"
    assert BlogPost._meta.db_table == "blog_posts"
    assert CategoryProduct._meta.db_table == "category_product"
    assert ProductProject._meta.db_table == "product_project"


def test_money_and_inventory_ownership_are_natural_django_fields() -> None:
    assert isinstance(ProductVariant._meta.get_field("price"), models.PositiveBigIntegerField)
    assert "price" not in {field.name for field in Product._meta.get_fields()}
    relation = Inventory._meta.get_field("product_variant")
    assert relation.primary_key is True
    assert relation.one_to_one is True


def test_constraint_metadata_contains_approved_invariants() -> None:
    constraint_names = {
        constraint.name
        for model in (Product, ProductVariant, Inventory, ProductImage, ProjectImage)
        for constraint in model._meta.constraints
    }
    assert {
        "products_pricing_unit_matches_mode",
        "product_variants_one_default",
        "product_variants_price_order",
        "product_variants_dimension_unit",
        "inventories_quantity_bounds",
        "product_images_one_primary",
        "project_images_one_primary",
    } <= constraint_names
