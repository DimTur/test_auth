import hashlib
import logging
import secrets
from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt
from django.conf import settings
from django.core.cache import cache
from django.db import transaction

from .models import UserSession

logger = logging.getLogger(__name__)


def _get_jwt_settings() -> dict:
    return getattr(settings, "JWT", {})


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _build_access_token(user_id: str, session_id: UUID) -> str:
    jwt_conf = _get_jwt_settings()
    now = datetime.now(UTC)
    payload = {
        "sub": user_id,
        "sid": str(session_id),
        "iat": now,
        "exp": now + timedelta(seconds=jwt_conf.get("ACCESS_TOKEN_LIFETIME", 900)),
        "type": "access",
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")


def _build_refresh_token() -> str:
    return secrets.token_urlsafe(48)


def _set_session_active(session_id: UUID) -> None:
    jwt_conf = _get_jwt_settings()
    ttl = jwt_conf.get("ACCESS_TOKEN_LIFETIME", 900)
    try:
        cache.set(f"session:active:{session_id}", "1", timeout=ttl)
    except Exception:
        logger.warning("Redis unavailable, skipping session cache set")


def _delete_session_cache(session_id: UUID) -> None:
    try:
        cache.delete(f"session:active:{session_id}")
    except Exception:
        logger.warning("Redis unavailable, skipping session cache delete")


def is_session_active(session_id: UUID) -> bool:
    try:
        cached = cache.get(f"session:active:{session_id}")
        if cached is not None:
            return cached == "1"
    except Exception:
        logger.warning("Redis unavailable, falling back to DB for session check")

    return UserSession.objects.filter(id=session_id, is_revoked=False).exists()


def decode_access_token(token: str) -> dict:
    jwt_conf = _get_jwt_settings()
    return jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=["HS256"],
        require=["sub", "sid", "iat", "exp", "type"],
        options={"leeway": jwt_conf.get("LEEWAY", 30)},
    )


def cleanup_revoked_sessions(user) -> int:
    return UserSession.objects.filter(user=user, is_revoked=True).delete()[0]


def create_session(
    user,
    ip_address: str | None = None,
    user_agent: str = "",
) -> tuple[str, str]:
    cleanup_revoked_sessions(user)

    refresh_token = _build_refresh_token()
    refresh_hash = _hash_token(refresh_token)

    session = UserSession.objects.create(
        user=user,
        refresh_hash=refresh_hash,
        ip_address=ip_address,
        user_agent=user_agent,
    )

    access_token = _build_access_token(user.pk, session.id)
    _set_session_active(session.id)

    return access_token, refresh_token


def rotate_refresh_token(
    old_refresh_token: str,
    ip_address: str | None = None,
    user_agent: str = "",
) -> tuple[str, str] | None:
    old_hash = _hash_token(old_refresh_token)

    with transaction.atomic():
        try:
            session = (
                UserSession.objects.select_for_update()
                .select_related("user")
                .get(refresh_hash=old_hash)
            )
        except UserSession.DoesNotExist:
            return None

        if session.is_revoked:
            _handle_reuse_detection(session.user)
            return None

        session.is_revoked = True
        session.save(update_fields=["is_revoked"])
        _delete_session_cache(session.id)

        new_refresh_token = _build_refresh_token()
        new_hash = _hash_token(new_refresh_token)

        new_session = UserSession.objects.create(
            user=session.user,
            refresh_hash=new_hash,
            ip_address=ip_address,
            user_agent=user_agent,
        )

    access_token = _build_access_token(session.user.pk, new_session.id)
    _set_session_active(new_session.id)

    return access_token, new_refresh_token


def revoke_session_by_refresh(refresh_token: str) -> bool:
    refresh_hash = _hash_token(refresh_token)
    try:
        session = UserSession.objects.get(refresh_hash=refresh_hash, is_revoked=False)
    except UserSession.DoesNotExist:
        return False

    session.is_revoked = True
    session.save(update_fields=["is_revoked"])
    _delete_session_cache(session.id)
    return True


def revoke_all_user_sessions(user) -> int:
    sessions = UserSession.objects.filter(user=user, is_revoked=False)
    session_ids = list(sessions.values_list("id", flat=True))

    count = sessions.update(is_revoked=True)

    for sid in session_ids:
        _delete_session_cache(sid)

    return count


def _handle_reuse_detection(user) -> None:
    count = revoke_all_user_sessions(user)
    logger.warning(
        "Refresh token reuse detected for user %s. Revoked %d sessions.",
        user.pk,
        count,
    )
