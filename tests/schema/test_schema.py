import pytest
from django.conf import settings
from django.db import connection

from apps.catalog.models import Product
from rvwood.settings import local

pytestmark = pytest.mark.django_db


def test_test_database_contains_all_legacy_tables() -> None:
    tables = set(connection.introspection.table_names())
    assert {
        "categories",
        "products",
        "category_product",
        "product_variants",
        "inventories",
        "product_images",
        "projects",
        "project_images",
        "product_project",
        "blog_posts",
    } <= tables


def test_ownership_mode_is_explicit() -> None:
    assert settings.LEGACY_SCHEMA_MANAGED is True
    assert local.LEGACY_SCHEMA_MANAGED is False
    assert Product._meta.managed is True
