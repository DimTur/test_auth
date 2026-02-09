from django.db import transaction
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response

from authentication.services import revoke_all_user_sessions
from core.exceptions import StandardResponse

from .serializers import UserProfileSerializer, UserUpdateSerializer


@api_view(["GET", "PATCH", "DELETE"])
@permission_classes([IsAuthenticated])
def profile_view(request: Request) -> Response:
    user = request.user

    if request.method == "GET":
        serializer = UserProfileSerializer(user)
        return StandardResponse.success(data=serializer.data)

    if request.method == "PATCH":
        serializer = UserUpdateSerializer(user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return StandardResponse.success(data=UserProfileSerializer(user).data)

    with transaction.atomic():
        user.is_active = False
        user.save(update_fields=["is_active"])
        user.delete(user=user)
        revoke_all_user_sessions(user)
    return StandardResponse.no_content()
