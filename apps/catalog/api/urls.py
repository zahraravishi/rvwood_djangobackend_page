from django.urls import path

from .views import ProductCollectionView, ProductDetailView

urlpatterns = [
    path("products", ProductCollectionView.as_view(), name="admin-product-create"),
    path("products/<int:product>", ProductDetailView.as_view(), name="admin-product-detail"),
]
