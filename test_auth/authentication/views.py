import logging

from django.conf import settings
from django.contrib.auth import authenticate
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.request import Request

from core.exceptions import AuthenticationError, StandardResponse

from .serializers import LoginSerializer, RegisterSerializer, UserResponseSerializer
from .services import create_session, revoke_session_by_refresh, rotate_refresh_token

logger = logging.getLogger(__name__)

REFRESH_COOKIE_NAME = "refresh_token"


def _get_client_ip(request: Request) -> str | None:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def _get_user_agent(request: Request) -> str:
    return request.META.get("HTTP_USER_AGENT", "")


def _get_refresh_cookie_settings() -> dict:
    jwt_conf = getattr(settings, "JWT", {})
    return {
        "key": REFRESH_COOKIE_NAME,
        "max_age": jwt_conf.get("REFRESH_TOKEN_LIFETIME", 2592000),
        "httponly": True,
        "secure": not settings.DEBUG,
        "samesite": "Strict",
        "path": "/api/auth/",
    }


def _set_refresh_cookie(response, refresh_token: str):
    cookie_settings = _get_refresh_cookie_settings()
    response.set_cookie(value=refresh_token, **cookie_settings)
    return response


def _delete_refresh_cookie(response):
    cookie_settings = _get_refresh_cookie_settings()
    response.delete_cookie(
        key=cookie_settings["key"],
        path=cookie_settings["path"],
        samesite=cookie_settings["samesite"],
    )
    return response


@api_view(["POST"])
@permission_classes([AllowAny])
@ensure_csrf_cookie
def register_view(request: Request):
    serializer = RegisterSerializer(data=request.data)
    if not serializer.is_valid():
        return StandardResponse.error(
            message="Validation error",
            code="validation_error",
            errors=serializer.errors,
        )

    user = serializer.save()
    access_token, refresh_token = create_session(
        user=user,
        ip_address=_get_client_ip(request),
        user_agent=_get_user_agent(request),
    )

    response = StandardResponse.created(
        data={
            "access_token": access_token,
            "user": UserResponseSerializer(user).data,
        },
        message="Registration successful",
    )
    return _set_refresh_cookie(response, refresh_token)


@api_view(["POST"])
@permission_classes([AllowAny])
@ensure_csrf_cookie
def login_view(request: Request):
    serializer = LoginSerializer(data=request.data)
    if not serializer.is_valid():
        raise AuthenticationError("Invalid email or password")

    user = authenticate(
        request,
        email=serializer.validated_data["email"],
        password=serializer.validated_data["password"],
    )
    if user is None:
        raise AuthenticationError("Invalid email or password")

    access_token, refresh_token = create_session(
        user=user,
        ip_address=_get_client_ip(request),
        user_agent=_get_user_agent(request),
    )

    response = StandardResponse.success(
        data={
            "access_token": access_token,
            "user": UserResponseSerializer(user).data,
        },
        message="Login successful",
    )
    return _set_refresh_cookie(response, refresh_token)


@api_view(["POST"])
@permission_classes([AllowAny])
@csrf_protect
def refresh_view(request: Request):
    refresh_token = request.COOKIES.get(REFRESH_COOKIE_NAME)
    if not refresh_token:
        raise AuthenticationError()

    result = rotate_refresh_token(
        old_refresh_token=refresh_token,
        ip_address=_get_client_ip(request),
        user_agent=_get_user_agent(request),
    )
    if result is None:
        response = StandardResponse.error(
            message="Authentication failed",
            code="authentication_failed",
            status_code=401,
        )
        return _delete_refresh_cookie(response)

    access_token, new_refresh_token = result

    response = StandardResponse.success(
        data={"access_token": access_token},
        message="Token refreshed",
    )
    return _set_refresh_cookie(response, new_refresh_token)


@api_view(["POST"])
@permission_classes([AllowAny])
@csrf_protect
def logout_view(request: Request):
    refresh_token = request.COOKIES.get(REFRESH_COOKIE_NAME)
    if refresh_token:
        revoke_session_by_refresh(refresh_token)

    response = StandardResponse.success(message="Logged out")
    return _delete_refresh_cookie(response)
