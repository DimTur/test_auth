import logging
from uuid import UUID

from django.contrib.auth import get_user_model
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from .services import decode_access_token, is_session_active

logger = logging.getLogger(__name__)

_AUTH_FAILED_MSG = "Authentication failed"


class JWTAuthentication(BaseAuthentication):
    keyword = "Bearer"

    def authenticate(self, request):
        header = request.META.get("HTTP_AUTHORIZATION", "")
        if not header.startswith(f"{self.keyword} "):
            return None

        token = header[len(self.keyword) + 1 :]

        try:
            payload = decode_access_token(token)
        except Exception:
            raise AuthenticationFailed(_AUTH_FAILED_MSG)

        if payload.get("type") != "access":
            raise AuthenticationFailed(_AUTH_FAILED_MSG)

        session_id_str = payload.get("sid")
        if not session_id_str:
            raise AuthenticationFailed(_AUTH_FAILED_MSG)

        try:
            session_id = UUID(session_id_str)
        except ValueError, TypeError:
            raise AuthenticationFailed(_AUTH_FAILED_MSG)

        if not is_session_active(session_id):
            raise AuthenticationFailed(_AUTH_FAILED_MSG)

        User = get_user_model()
        try:
            user = User.objects.get(pk=payload["sub"], is_active=True)
        except User.DoesNotExist:
            raise AuthenticationFailed(_AUTH_FAILED_MSG)

        return (user, payload)

    def authenticate_header(self, request) -> str:
        return self.keyword
