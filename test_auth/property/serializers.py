from rest_framework import serializers

from .models import Property, PropertyStatus, PropertyType


class PropertyListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Property
        fields = (
            "id",
            "title",
            "property_type",
            "address",
            "area",
            "price",
            "rooms",
            "status",
            "created_at",
        )
        read_only_fields = fields


class PropertyDetailSerializer(serializers.ModelSerializer):
    owner = serializers.SerializerMethodField()

    class Meta:
        model = Property
        fields = (
            "id",
            "title",
            "description",
            "property_type",
            "address",
            "area",
            "price",
            "rooms",
            "status",
            "owner",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields

    def get_owner(self, obj: Property) -> dict:
        return {
            "id": obj.owner.pk,
            "email": obj.owner.email,
            "display_name": obj.owner.get_display_name(),
        }


class PropertyCreateSerializer(serializers.ModelSerializer):
    property_type = serializers.ChoiceField(choices=PropertyType.choices)
    status = serializers.ChoiceField(
        choices=PropertyStatus.choices,
        default=PropertyStatus.ACTIVE,
    )

    class Meta:
        model = Property
        fields = (
            "title",
            "description",
            "property_type",
            "address",
            "area",
            "price",
            "rooms",
            "status",
        )


class PropertyUpdateSerializer(serializers.ModelSerializer):
    property_type = serializers.ChoiceField(
        choices=PropertyType.choices, required=False
    )
    status = serializers.ChoiceField(choices=PropertyStatus.choices, required=False)

    class Meta:
        model = Property
        fields = (
            "title",
            "description",
            "property_type",
            "address",
            "area",
            "price",
            "rooms",
            "status",
        )
        extra_kwargs = {field: {"required": False} for field in fields}
