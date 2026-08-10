from django.conf import settings
from django.core.checks import Tags, Warning, register


@register(Tags.database, deploy=True)
def legacy_schema_ownership_check(app_configs: object, **kwargs: object) -> list[Warning]:
    if settings.LEGACY_SCHEMA_MANAGED:
        return []
    return [
        Warning(
            "Django is mapping a legacy-owned database schema and must not run schema migrations.",
            hint="Keep this mode until the documented PostgreSQL ownership cutover is completed.",
            id="rvwood.W001",
        )
    ]
