from django.conf import settings
from django.db import models

from core.models import BaseModelAbstract


class PropertyType(models.TextChoices):
    APARTMENT = "apartment", "Apartment"
    HOUSE = "house", "House"
    LAND = "land", "Land"
    COMMERCIAL = "commercial", "Commercial"


class PropertyStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    SOLD = "sold", "Sold"
    RENTED = "rented", "Rented"


class Property(BaseModelAbstract):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="properties",
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, default="")
    property_type = models.CharField(max_length=20, choices=PropertyType.choices)
    address = models.CharField(max_length=300)
    area = models.DecimalField(max_digits=10, decimal_places=2)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    rooms = models.PositiveSmallIntegerField(null=True, blank=True)
    status = models.CharField(
        max_length=10,
        choices=PropertyStatus.choices,
        default=PropertyStatus.ACTIVE,
    )

    class Meta:
        db_table = "properties"
        ordering = ["-created_at"]
        verbose_name_plural = "properties"

    def __str__(self) -> str:
        return self.title
