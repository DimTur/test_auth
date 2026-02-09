from django.contrib.auth import get_user_model
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response

from core.exceptions import NotFoundError, StandardResponse

from .models import Role, UserRole
from .permissions import IsAdmin
from .serializers import (
    AdminUserListSerializer,
    RoleCreateSerializer,
    RoleSerializer,
    UserRoleUpdateSerializer,
)

User = get_user_model()


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated, IsAdmin])
def role_list_view(request: Request) -> Response:
    if request.method == "GET":
        roles = Role.objects.all().order_by("name")
        serializer = RoleSerializer(roles, many=True)
        return StandardResponse.success(data=serializer.data)

    serializer = RoleCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return StandardResponse.created(
        data=RoleSerializer(serializer.instance).data,
        message="Role created",
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated, IsAdmin])
def admin_user_list_view(request: Request) -> Response:
    from rest_framework.pagination import PageNumberPagination

    users = User.objects.prefetch_related("user_roles__role").order_by("-created_at")
    paginator = PageNumberPagination()
    paginated = paginator.paginate_queryset(users, request)
    serializer = AdminUserListSerializer(paginated, many=True)
    return paginator.get_paginated_response(serializer.data)


@api_view(["PATCH"])
@permission_classes([IsAuthenticated, IsAdmin])
def admin_user_roles_view(request: Request, pk: str) -> Response:
    try:
        target_user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        raise NotFoundError("User not found")

    serializer = UserRoleUpdateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    role_codenames = serializer.validated_data["roles"]
    roles = Role.objects.filter(codename__in=role_codenames)

    UserRole.objects.filter(user=target_user).delete()
    UserRole.objects.bulk_create(
        [UserRole(user=target_user, role=role) for role in roles]
    )

    return StandardResponse.success(
        data={"roles": role_codenames},
        message="User roles updated",
    )
