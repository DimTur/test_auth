from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response

from core.exceptions import NotFoundError, StandardResponse

from .models import Property
from .serializers import (
    PropertyCreateSerializer,
    PropertyDetailSerializer,
    PropertyListSerializer,
    PropertyUpdateSerializer,
)


def _get_user_property(user, pk: str) -> Property:
    try:
        if user.has_role("admin"):
            return Property.objects.get(pk=pk)
        return Property.objects.get(pk=pk, owner=user)
    except Property.DoesNotExist:
        raise NotFoundError("Property not found")


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def property_list_view(request: Request) -> Response:
    if request.method == "GET":
        from rest_framework.pagination import PageNumberPagination

        if request.user.has_role("admin"):
            properties = Property.objects.all()
        else:
            properties = Property.objects.filter(owner=request.user)
        paginator = PageNumberPagination()
        paginated = paginator.paginate_queryset(properties, request)
        serializer = PropertyListSerializer(paginated, many=True)
        return paginator.get_paginated_response(serializer.data)

    serializer = PropertyCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save(
        owner=request.user,
        created_by=request.user,
        updated_by=request.user,
    )
    return StandardResponse.created(
        data=PropertyDetailSerializer(serializer.instance).data,
        message="Property created",
    )


@api_view(["GET", "PATCH", "DELETE"])
@permission_classes([IsAuthenticated])
def property_detail_view(request: Request, pk: str) -> Response:
    prop = _get_user_property(request.user, pk)

    if request.method == "GET":
        serializer = PropertyDetailSerializer(prop)
        return StandardResponse.success(data=serializer.data)

    if request.method == "PATCH":
        serializer = PropertyUpdateSerializer(prop, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save(updated_by=request.user)
        return StandardResponse.success(
            data=PropertyDetailSerializer(prop).data,
            message="Property updated",
        )

    prop.delete(user=request.user)
    return StandardResponse.no_content(message="Property deleted")
