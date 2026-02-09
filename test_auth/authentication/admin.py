from django.contrib import admin

from .models import UserSession


@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "is_revoked",
        "ip_address",
        "created_at",
        "last_refreshed_at",
    )
    list_filter = ("is_revoked", "created_at")
    search_fields = ("user__email", "ip_address")
    readonly_fields = (
        "id",
        "user",
        "refresh_hash",
        "ip_address",
        "user_agent",
        "created_at",
        "last_refreshed_at",
    )
    actions = ["revoke_sessions"]

    @admin.action(description="Revoke selected sessions")
    def revoke_sessions(self, request, queryset) -> None:
        queryset.update(is_revoked=True)
