import pytest
from django.db import connection

pytestmark = [pytest.mark.django_db, pytest.mark.postgresql]


def test_postgresql_contract_placeholder_is_explicit() -> None:
    if connection.vendor != "postgresql":
        pytest.skip("PostgreSQL integration database is unavailable.")
    with connection.cursor() as cursor:
        cursor.execute("select version()")
        assert "PostgreSQL" in cursor.fetchone()[0]
