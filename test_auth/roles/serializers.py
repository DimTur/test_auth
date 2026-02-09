from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Role, UserRole

User = get_user_model()


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ("id", "name", "codename", "description", "created_at")
        read_only_fields = fields


class RoleCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ("name", "codename", "description")

    def validate_codename(self, value: str) -> str:
        return value.lower().strip()


class UserRoleUpdateSerializer(serializers.Serializer):
    roles = serializers.ListField(
        child=serializers.CharField(max_length=50),
        allow_empty=True,
    )

    def validate_roles(self, value: list[str]) -> list[str]:
        existing = set(Role.objects.values_list("codename", flat=True))
        invalid = set(value) - existing
        if invalid:
            raise serializers.ValidationError(
                f"Unknown roles: {', '.join(sorted(invalid))}"
            )
        return value


class AdminUserListSerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()
    display_name = serializers.CharField(source="get_display_name", read_only=True)

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "first_name",
            "last_name",
            "display_name",
            "is_active",
            "roles",
            "created_at",
        )
        read_only_fields = fields

    def get_roles(self, obj) -> list[str]:
        return list(obj.user_roles.values_list("role__codename", flat=True))
