from rest_framework.authentication import BaseAuthentication
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView


class AdminAPIView(APIView):
    """Temporary admin boundary; replace AllowAny when admin auth/RBAC is implemented."""

    authentication_classes: list[type[BaseAuthentication]] = []
    permission_classes = [AllowAny]
