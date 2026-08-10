from typing import Any

from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response

from apps.core.api import AdminAPIView
from apps.core.responses import api_success
from apps.core.schema import error_response, success_envelope

from ..selectors import get_product_for_edit
from ..services.product_writer import ProductWriter
from .serializers import (
    ProductDetailSerializer,
    StoreProductSerializer,
    UpdateProductSerializer,
)

PRODUCT_TAG = ["Admin Products"]


class ProductCollectionView(AdminAPIView):
    @extend_schema(
        operation_id="admin_products_create",
        tags=PRODUCT_TAG,
        request=StoreProductSerializer,
        responses={
            201: success_envelope("ProductCreateSuccess", ProductDetailSerializer()),
            409: error_response("The write raced a database constraint."),
            422: error_response("The product aggregate is invalid."),
            500: error_response("An unexpected server error occurred."),
        },
    )
    def post(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        serializer = StoreProductSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = ProductWriter().create(dict(serializer.validated_data))
        return api_success(request, ProductDetailSerializer(product).data, status.HTTP_201_CREATED)


class ProductDetailView(AdminAPIView):
    @extend_schema(
        operation_id="admin_products_retrieve",
        tags=PRODUCT_TAG,
        responses={
            200: success_envelope("ProductDetailSuccess", ProductDetailSerializer()),
            404: error_response("The product does not exist."),
            500: error_response("An unexpected server error occurred."),
        },
    )
    def get(self, request: Request, product: int, *args: Any, **kwargs: Any) -> Response:
        instance = get_product_for_edit(product)
        return api_success(request, ProductDetailSerializer(instance).data)

    @extend_schema(
        operation_id="admin_products_partial_update",
        tags=PRODUCT_TAG,
        request=UpdateProductSerializer,
        responses={
            200: success_envelope("ProductUpdateSuccess", ProductDetailSerializer()),
            404: error_response("The product does not exist."),
            409: error_response("The write raced a database constraint."),
            422: error_response("The supplied changes are invalid."),
            500: error_response("An unexpected server error occurred."),
        },
    )
    def patch(self, request: Request, product: int, *args: Any, **kwargs: Any) -> Response:
        instance = get_product_for_edit(product)
        serializer = UpdateProductSerializer(instance=instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated = ProductWriter().update(instance, dict(serializer.validated_data))
        return api_success(request, ProductDetailSerializer(updated).data)
