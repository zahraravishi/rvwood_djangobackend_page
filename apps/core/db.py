from django.conf import settings

LEGACY_APP_LABELS = {"catalog", "inventory", "projects", "content"}


class LegacySchemaRouter:
    def allow_migrate(self, db: str, app_label: str, **hints: object) -> bool | None:
        if app_label in LEGACY_APP_LABELS:
            return bool(settings.LEGACY_SCHEMA_MANAGED)
        return None
