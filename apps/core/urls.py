from django.urls import path

from .views import ping, ready, up

urlpatterns = [
    path("up", up),
    path("ready", ready),
    path("api/v1/ping", ping),
]
