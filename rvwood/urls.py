from django.urls import include, path

urlpatterns = [
    path("", include("apps.core.urls")),
    path("api/v1/admin/", include("apps.catalog.api.urls")),
]
