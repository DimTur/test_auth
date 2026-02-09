from rest_framework.exceptions import APIException
from rest_framework import status


class BaseAPIException(APIException):
    """Base class for all custom API exceptions"""

    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "An error occurred"
    default_code = "error"

    def __init__(self, detail=None, code=None, status_code=None):
        if detail is None:
            detail = self.default_detail
        if code is None:
            code = self.default_code
        if status_code is not None:
            self.status_code = status_code

        super().__init__(detail, code)


class ValidationError(BaseAPIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Data validation error"
    default_code = "validation_error"


class NotFoundError(BaseAPIException):
    status_code = status.HTTP_404_NOT_FOUND
    default_detail = "Object not found"
    default_code = "not_found"


class PermissionDeniedError(BaseAPIException):
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = "Access denied"
    default_code = "permission_denied"


class AuthenticationError(BaseAPIException):
    status_code = status.HTTP_401_UNAUTHORIZED
    default_detail = "Authentication failed"
    default_code = "authentication_failed"


class ConflictError(BaseAPIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = "Data conflict"
    default_code = "conflict"


class ServerError(BaseAPIException):
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_detail = "Internal server error"
    default_code = "server_error"
