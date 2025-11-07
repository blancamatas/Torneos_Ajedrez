from rest_framework.response import Response
from rest_framework import status
from djoser.views import UserViewSet as DjoserUserViewSet


class CustomUserViewSet(DjoserUserViewSet):
    def create(self, request, *args, **kwargs):
        return Response(
            {"detail": "La creación de usuarios no está permitida."},
            status=status.HTTP_405_METHOD_NOT_ALLOWED,
        )
