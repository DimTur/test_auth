from django.core.validators import RegexValidator
from rest_framework import serializers

from users.models import User


class UserProfileSerializer(serializers.ModelSerializer):
    display_name = serializers.CharField(source="get_display_name", read_only=True)
    roles = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "first_name",
            "last_name",
            "phone",
            "email_verified",
            "avatar_url",
            "display_name",
            "roles",
            "created_at",
        )
        read_only_fields = fields

    def get_roles(self, obj) -> list[str]:
        return list(obj.user_roles.values_list("role__codename", flat=True))


class UserUpdateSerializer(serializers.ModelSerializer):
    phone = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=20,
        validators=[RegexValidator(r"^\+?\d{7,15}$")],
    )

    class Meta:
        model = User
        fields = ("first_name", "last_name", "phone", "avatar_url")
