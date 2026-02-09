from django.conf import settings
from django.db import models

from core.models import TimeStampedModelAbstract


class Role(TimeStampedModelAbstract):
    name = models.CharField(max_length=100, unique=True)
    codename = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, default="")

    class Meta:
        db_table = "roles"

    def __str__(self):
        return self.name


class UserRole(TimeStampedModelAbstract):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="user_roles",
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name="user_roles",
    )

    class Meta:
        db_table = "user_roles"
        unique_together = [("user", "role")]

    def __str__(self):
        return f"{self.user} - {self.role}"
