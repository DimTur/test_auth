import uuid

from django.conf import settings
from django.db import models


class UserSession(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sessions",
    )
    refresh_hash = models.CharField(max_length=64, unique=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True, default="")
    is_revoked = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_refreshed_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "user_sessions"
        indexes = [
            models.Index(
                fields=["user", "is_revoked"], name="idx_session_user_revoked"
            ),
        ]

    def __str__(self) -> str:
        status = "revoked" if self.is_revoked else "active"
        return f"Session {self.id} ({self.user_id}) [{status}]"
