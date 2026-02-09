from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models

from core.models.mixins import (
    ShortUUIDMixin,
    SoftDeleteMixinAbstract,
    TimeStampedMixinAbstract,
)


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True")

        return self.create_user(email, password, **extra_fields)


class User(
    ShortUUIDMixin,
    TimeStampedMixinAbstract,
    SoftDeleteMixinAbstract,
    AbstractUser,
):
    class Meta:
        db_table = "users"
        verbose_name = "user"
        verbose_name_plural = "users"

    username = None
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    email_verified = models.BooleanField(default=False)
    avatar_url = models.URLField(max_length=255, blank=True, default="")

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.email

    def get_display_name(self):
        if self.first_name:
            return self.get_full_name()
        return self.email

    def verify_email(self):
        self.email_verified = True
        self.save(update_fields=["email_verified", "updated_at"])

    def has_role(self, codename: str) -> bool:
        return self.user_roles.filter(role__codename=codename).exists()

    def get_role_codenames(self) -> set[str]:
        return set(self.user_roles.values_list("role__codename", flat=True))

    @property
    def is_admin_role(self) -> bool:
        return self.has_role("admin")

    @property
    def has_verified_contact(self):
        return self.email_verified or bool(self.phone)
